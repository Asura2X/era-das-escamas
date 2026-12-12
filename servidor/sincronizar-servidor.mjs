#!/usr/bin/env node
// Sincroniza o servidor da BlazeHosting com um .mrpack do Era das Escamas (instala ou atualiza).
//
//   BLAZE_API_KEY=...  BLAZE_SERVER=<identifier>  node sincronizar-servidor.mjs <arquivo.mrpack | URL> [opções]
//
// Opções:
//   --dry-run         só mostra o que seria feito, sem mexer no servidor
//   --no-restart      não liga o servidor no fim (por padrão liga se ele estava ligado)
//   --start           liga o servidor no fim mesmo que estivesse desligado
//   --assume-loader   não instala o NeoForge (só registra a versão que já está no servidor)
//   --clean           apaga de /mods os .jar que não são do pack (por padrão só apaga o que o próprio script instalou)
//   --mods-dir=PASTA  usa os .jar dessa pasta (conferidos pelo SHA-1) em vez de baixar do Modrinth (acelera a 1ª instalação)
//   --aviso=SEGUNDOS  quanto tempo avisar os jogadores no chat antes de reiniciar (padrão 60; 0 = sem aviso)
//   --sem-backup      não faz backup antes de atualizar (por padrão faz, se o plano tiver backups)
//
// Variáveis: BLAZE_API_KEY (chave de API do painel, obrigatória), BLAZE_SERVER (identifier do servidor, obrigatória),
//            JAVA_BIN (caminho do java 21, só se o NeoForge precisar ser instalado; padrão: "java").
//
// O que ele faz:
//  1. lê o .mrpack e separa os mods que valem pro servidor (o Modrinth diz quais são só de cliente);
//  2. se algo mudou: avisa no chat, desliga o servidor e faz um backup;
//  3. se a versão do NeoForge mudou, instala a nova (instalador oficial) e envia as bibliotecas;
//  4. baixa do Modrinth (conferindo o SHA-1) só os mods que faltam ou mudaram e envia ao servidor; apaga os que saíram;
//  5. envia as configs do pack que mudaram desde a última vez (configs editadas no servidor e não alteradas pelo pack ficam);
//  6. grava /era-sync-manifest.json no servidor pra saber o que mudou na próxima vez, e liga o servidor de novo.
// Nunca mexe em: mundos, server.properties, ops, whitelist, backups, logs.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import crypto from "node:crypto";
import { execFile, execFileSync } from "node:child_process";

const args = process.argv.slice(2);
const has = (f) => args.includes(f);
const SRC = args.find((a) => !a.startsWith("--"));
const DRY = has("--dry-run");
const CLEAN = has("--clean");
const KEY = process.env.BLAZE_API_KEY;
const SERVER = process.env.BLAZE_SERVER;
const JAVA = process.env.JAVA_BIN || "java";
if (!SRC) fail("Uso: node sincronizar-servidor.mjs <arquivo.mrpack | URL> [--dry-run]");
if (!KEY || !SERVER) fail("Defina BLAZE_API_KEY e BLAZE_SERVER.");

const API = `https://painel.blazebr.com/api/client/servers/${SERVER}`;
const UA = "era-das-escamas-sync";
const MANIFEST = "/era-sync-manifest.json";
// Opções de JVM (flags do Aikar) + heap com folga: o painel inicia com -Xmx igual à RAM toda do plano, sem folga pra memória fora do heap.
const JVM_FLAGS = [
  "-Xms4G", "-Xmx12G", "-XX:+UseG1GC", "-XX:+ParallelRefProcEnabled", "-XX:MaxGCPauseMillis=200", "-XX:+UnlockExperimentalVMOptions",
  "-XX:+DisableExplicitGC", "-XX:G1NewSizePercent=30", "-XX:G1MaxNewSizePercent=40", "-XX:G1HeapRegionSize=8M", "-XX:G1ReservePercent=20",
  "-XX:G1HeapWastePercent=5", "-XX:G1MixedGCCountTarget=4", "-XX:InitiatingHeapOccupancyPercent=15", "-XX:G1MixedGCLiveThresholdPercent=90",
  "-XX:G1RSetUpdatingPauseTimePercent=5", "-XX:SurvivorRatio=32", "-XX:+PerfDisableSharedMem", "-XX:MaxTenuringThreshold=1",
].join("\n");

function fail(msg) { console.error(msg); process.exit(1); }
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha1 = (buf) => crypto.createHash("sha1").update(buf).digest("hex");
const log = (...a) => console.log(...a);

async function api(method, p, body) {
  const isText = typeof body === "string";
  for (let tentativa = 1; ; tentativa++) {
    const r = await fetch(API + p, {
      method,
      headers: { Authorization: `Bearer ${KEY}`, Accept: "application/json", "User-Agent": UA, ...(body === undefined ? {} : { "Content-Type": isText ? "text/plain" : "application/json" }) },
      body: body === undefined ? undefined : isText ? body : JSON.stringify(body),
    });
    const text = await r.text();
    if (r.status === 429 && tentativa <= 8) { // limite de chamadas do painel: espera o tempo que ele pede
      const espera = Math.min(Number(r.headers.get("retry-after")) || 30, 600);
      log(`   (painel pediu pausa de ${espera}s)`);
      await sleep(espera * 1000 + 500);
      continue;
    }
    if (!r.ok) throw new Error(`${method} ${p} -> HTTP ${r.status} ${text.slice(0, 200)}`);
    return text && text[0] !== "<" ? (() => { try { return JSON.parse(text); } catch { return text; } })() : text;
  }
}
async function pool(items, n, fn) {
  let i = 0, done = 0;
  await Promise.all(Array.from({ length: n }, async () => { while (i < items.length) { const it = items[i++]; await fn(it); done++; if (done % 25 === 0) log(`   ${done}/${items.length}`); } }));
}
async function retry(label, fn, tries = 4) {
  for (let t = 1; ; t++) { try { return await fn(); } catch (e) { if (t >= tries) throw new Error(`${label}: ${e.message}`); await sleep(1500 * t); } }
}
const listDir = async (dir) => ((await api("GET", `/files/list?directory=${encodeURIComponent(dir)}`)).data || []).map((f) => f.attributes);
const readServerFile = async (file) => { try { return await api("GET", `/files/contents?file=${encodeURIComponent(file)}`); } catch { return null; } };
const writeServerFile = (file, text) => api("POST", `/files/write?file=${encodeURIComponent(file)}`, text);

// upload assinado do Wings, via curl (o fetch do Node falha em arquivos grandes)
async function uploadFile(localPath, remoteDir) {
  return retry(`upload ${path.basename(localPath)}`, async () => {
    const url = (await api("GET", "/files/upload")).attributes.url;
    const code = await new Promise((res, rej) => execFile("curl", ["-s", "-o", process.platform === "win32" ? "NUL" : "/dev/null", "-w", "%{http_code}", "-F", `files=@${localPath}`, `${url}&directory=${encodeURIComponent(remoteDir)}`], (e, out) => (e ? rej(e) : res(out.trim()))));
    if (code !== "200") throw new Error(`HTTP ${code}`);
  });
}
function* walk(dir) { for (const e of fs.readdirSync(dir, { withFileTypes: true })) { const p = path.join(dir, e.name); if (e.isDirectory()) yield* walk(p); else yield p; } }

// jars que já existem aqui (ex.: a pasta mods do perfil do Modrinth App): evita baixar de novo o que já temos
const localJars = new Map(); // sha1 -> caminho
const modsDirArg = args.find((a) => a.startsWith("--mods-dir="))?.slice("--mods-dir=".length);
if (modsDirArg) for (const p of walk(modsDirArg)) if (p.endsWith(".jar")) localJars.set(sha1(fs.readFileSync(p)), p);

// ---------------------------------------------------------------- 1. o .mrpack
const work =fs.mkdtempSync(path.join(os.tmpdir(), "era-sync-"));
let mrpack = SRC;
if (/^https?:\/\//.test(SRC)) {
  mrpack = path.join(work, "pack.mrpack");
  log(`Baixando ${SRC} ...`);
  const r = await fetch(SRC, { headers: { "User-Agent": UA } });
  if (!r.ok) fail(`Não consegui baixar o .mrpack: HTTP ${r.status}`);
  fs.writeFileSync(mrpack, Buffer.from(await r.arrayBuffer()));
}
const extracted = path.join(work, "x");
fs.mkdirSync(extracted);
execFileSync("unzip", ["-q", "-o", mrpack, "-d", extracted]);
const idx = JSON.parse(fs.readFileSync(path.join(extracted, "modrinth.index.json"), "utf8"));
const neoforge = idx.dependencies?.neoforge;
if (!neoforge || idx.dependencies.minecraft !== "1.21.1") fail(`Pack inesperado: ${JSON.stringify(idx.dependencies)}`);
log(`Pack: ${idx.name} ${idx.versionId} (Minecraft ${idx.dependencies.minecraft}, NeoForge ${neoforge})`);

// ---------------------------------------------------------------- 2. quais mods valem pro servidor
const modFiles = idx.files.filter((f) => f.path.startsWith("mods/"));
const mj = { "User-Agent": UA, "Content-Type": "application/json" };
const byHash = await (await fetch("https://api.modrinth.com/v2/version_files", { method: "POST", headers: mj, body: JSON.stringify({ hashes: modFiles.map((f) => f.hashes.sha1), algorithm: "sha1" }) })).json();
const projIds = [...new Set(Object.values(byHash).map((v) => v.project_id))];
const projects = {};
for (let i = 0; i < projIds.length; i += 100) {
  for (const p of await (await fetch(`https://api.modrinth.com/v2/projects?ids=${encodeURIComponent(JSON.stringify(projIds.slice(i, i + 100)))}`, { headers: mj })).json()) projects[p.id] = p;
}
const serverMods = []; // {name, url, size, sha1}
const clientOnly = [];
for (const f of modFiles) {
  const proj = projects[byHash[f.hashes.sha1]?.project_id];
  const unsupported = f.env?.server === "unsupported" || proj?.server_side === "unsupported";
  const name = path.posix.basename(f.path);
  if (unsupported) clientOnly.push(proj?.title || name);
  else serverMods.push({ name, url: f.downloads[0], size: f.fileSize, sha1: f.hashes.sha1 });
}
// arquivos do pack (overrides e server-overrides): configs e mods próprios
const packFiles = new Map(); // caminho no servidor -> caminho local
for (const root of ["overrides", "server-overrides"]) {
  const dir = path.join(extracted, root);
  if (!fs.existsSync(dir)) continue;
  for (const p of walk(dir)) packFiles.set(path.relative(dir, p).split(path.sep).join("/"), p);
}
const ownMods = [...packFiles.keys()].filter((k) => /^mods\/[^/]+\.jar$/.test(k));
const desiredJars = new Set([...serverMods.map((m) => m.name), ...ownMods.map((k) => path.posix.basename(k))]);
log(`Mods do Modrinth no servidor: ${serverMods.length} | só de cliente (ignorados): ${clientOnly.length} | mods próprios do pack: ${ownMods.length}`);

// ---------------------------------------------------------------- 3. estado atual do servidor
let manifest = null;
const mtext = await readServerFile(MANIFEST);
if (mtext) { try { manifest = typeof mtext === "string" ? JSON.parse(mtext) : mtext; } catch { /* ignora */ } }
const onServer = new Map((await listDir("/mods").catch(() => [])).filter((f) => f.is_file).map((f) => [f.name, f.size]));
const toPull = serverMods.filter((m) => onServer.get(m.name) !== m.size);
const previousJars = new Set(manifest?.mods || []);
const toDelete = [...onServer.keys()].filter((n) => n.endsWith(".jar") && !desiredJars.has(n) && (CLEAN || previousJars.has(n)));
const packOverrides = [...packFiles.entries()].filter(([k]) => !k.startsWith("mods/")).map(([k, p]) => ({ rel: k, local: p, sha: sha1(fs.readFileSync(p)) }));
const oldSha = manifest?.overrides || {};
const toUpload = [...packFiles.entries()].map(([k, p]) => ({ rel: k, local: p, sha: sha1(fs.readFileSync(p)) })).filter((f) => oldSha[f.rel] !== f.sha || (f.rel.startsWith("mods/") && onServer.get(path.posix.basename(f.rel)) !== fs.statSync(f.local).size));
const loaderChanged = manifest?.neoforge !== neoforge;

log("\nPlano:");
log(` - NeoForge: ${loaderChanged ? `instalar ${neoforge}${has("--assume-loader") ? " (só registrar, já instalado)" : ""}` : `já está na ${neoforge}`}`);
log(` - Mods a baixar: ${toPull.length} | a apagar: ${toDelete.length}`);
log(` - Arquivos do pack a enviar: ${toUpload.length} de ${packFiles.size}`);
if (toDelete.length) log(`   apagar: ${toDelete.join(", ")}`);
if (DRY) { log("\n--dry-run: nada foi alterado."); process.exit(0); }
if (!toPull.length && !toDelete.length && !toUpload.length && !loaderChanged) { log("\nServidor já está igual ao pack. Nada a fazer."); process.exit(0); }

// ---------------------------------------------------------------- 4. avisa, desliga e faz backup
const state = async () => (await api("GET", "/resources")).attributes.current_state;
const wasRunning = (await state()) !== "offline";
const AVISO = Number(args.find((a) => a.startsWith("--aviso="))?.slice("--aviso=".length) ?? 60);
if (wasRunning) {
  if (AVISO > 0) {
    log(`\nAvisando os jogadores (${AVISO}s)...`);
    const say = (t) => api("POST", "/command", { command: `say ${t}` }).catch(() => {});
    await say(`O servidor vai ${has("--no-restart") ? "desligar" : "reiniciar"} em ${AVISO} segundos para atualizar o Era das Escamas para a versão ${idx.versionId}. Atualize o seu jogo também!`);
    await sleep(Math.max(0, AVISO - 10) * 1000);
    await say(`${has("--no-restart") ? "Desligando" : "Reiniciando"} em 10 segundos...`);
    await sleep(Math.min(AVISO, 10) * 1000);
  }
  log("Desligando o servidor...");
  await api("POST", "/power", { signal: "stop" });
  for (let i = 0; i < 40 && (await state()) !== "offline"; i++) await sleep(5000);
  if ((await state()) !== "offline") { await api("POST", "/power", { signal: "kill" }); await sleep(5000); }
}
if (!has("--sem-backup")) {
  // Backup do servidor inteiro antes de mexer. Se o limite do plano estiver cheio, apaga o backup automático mais antigo
  // (só os que este script criou, com nome "Antes da ..."; backups feitos à mão e bloqueados nunca são apagados).
  const limite = (await api("GET", "")).attributes.feature_limits?.backups ?? 0;
  const existentes = ((await api("GET", "/backups")).data || []).map((b) => b.attributes);
  let podeFazer = limite > 0;
  if (podeFazer && existentes.length >= limite) {
    const velho = existentes.filter((b) => !b.is_locked && /^Antes da /.test(b.name)).sort((a, b) => new Date(a.created_at) - new Date(b.created_at))[0];
    if (velho) { log(`Apagando o backup automático mais antigo (${velho.name}) para caber o novo...`); await api("DELETE", `/backups/${velho.uuid}`); }
    else { podeFazer = false; log("AVISO: limite de backups cheio com backups seus; seguindo sem backup."); }
  }
  if (podeFazer) {
    log("Fazendo backup antes de atualizar...");
    const b = (await api("POST", "/backups", { name: `Antes da ${idx.versionId}` })).attributes;
    let ok = false;
    for (let i = 0; i < 360 && !ok; i++) {
      await sleep(5000);
      const a = (await api("GET", `/backups/${b.uuid}`)).attributes;
      if (a.completed_at) { if (!a.is_successful) fail("O backup falhou; nada foi alterado. Ligue o servidor pelo painel (Reiniciar)."); ok = true; }
    }
    if (!ok) fail("O backup demorou mais de 30 min; nada foi alterado.");
    log("Backup concluído.");
  }
}

// ---------------------------------------------------------------- 5. NeoForge
if (loaderChanged && !has("--assume-loader")) {
  log(`\nInstalando o NeoForge ${neoforge} ...`);
  const base = `https://maven.neoforged.net/releases/net/neoforged/neoforge/${neoforge}/neoforge-${neoforge}-installer.jar`;
  const instDir = path.join(work, "installer"), outDir = path.join(work, "server");
  fs.mkdirSync(instDir); fs.mkdirSync(outDir);
  const jar = path.join(instDir, "installer.jar");
  fs.writeFileSync(jar, Buffer.from(await (await fetch(base)).arrayBuffer()));
  const expect = (await (await fetch(base + ".sha1")).text()).trim();
  if (sha1(fs.readFileSync(jar)) !== expect) fail("SHA-1 do instalador do NeoForge não confere.");
  execFileSync(JAVA, ["-jar", jar, "--installServer", outDir], { stdio: "inherit", cwd: outDir });
  await api("POST", "/files/delete", { root: "/", files: ["libraries"] }).catch(() => {});
  const libs = [...walk(path.join(outDir, "libraries"))];
  await pool(libs, 4, (p) => uploadFile(p, path.posix.join("/libraries", path.relative(path.join(outDir, "libraries"), path.dirname(p)).split(path.sep).join("/"))));
  const nfArgs = fs.readFileSync(path.join(outDir, "libraries/net/neoforged/neoforge", neoforge, "unix_args.txt"), "utf8");
  await writeServerFile("/unix_args.txt", `${JVM_FLAGS}\n${nfArgs}`);
}

// ---------------------------------------------------------------- 6. mods e arquivos do pack
if (toDelete.length) { log(`\nApagando ${toDelete.length} mod(s) que saíram do pack...`); await api("POST", "/files/delete", { root: "/mods", files: toDelete }); }
if (toPull.length) {
  // O files/pull do painel só aceita 10 chamadas a cada ~5 min; então baixamos daqui (conferindo o SHA-1) e enviamos pelo upload.
  log(`\nBaixando ${toPull.length} mod(s) do Modrinth e enviando ao servidor...`);
  const dl = path.join(work, "dl");
  fs.mkdirSync(dl, { recursive: true });
  await pool(toPull, 4, async (m) => {
    const dest = path.join(dl, m.name);
    const cached = localJars.get(m.sha1);
    if (cached) fs.copyFileSync(cached, dest);
    else await retry(`download ${m.name}`, async () => {
      const r = await fetch(m.url, { headers: { "User-Agent": UA } });
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const buf = Buffer.from(await r.arrayBuffer());
      if (sha1(buf) !== m.sha1) throw new Error("SHA-1 não confere");
      fs.writeFileSync(dest, buf);
    });
    await uploadFile(dest, "/mods");
    fs.rmSync(dest, { force: true });
  });
}
if (toUpload.length) {
  log(`\nEnviando ${toUpload.length} arquivo(s) do pack (configs e mods próprios)...`);
  await pool(toUpload, 4, (f) => uploadFile(f.local, path.posix.join("/", path.posix.dirname(f.rel))));
}

// ---------------------------------------------------------------- 7. confere e registra
const after = new Map((await listDir("/mods")).filter((f) => f.is_file).map((f) => [f.name, f.size]));
const sizes = new Map([...serverMods.map((m) => [m.name, m.size]), ...ownMods.map((k) => [path.posix.basename(k), fs.statSync(packFiles.get(k)).size])]);
const bad = [...desiredJars].filter((n) => after.get(n) !== sizes.get(n));
if (bad.length) fail(`ATENÇÃO: ${bad.length} mod(s) ausentes ou com tamanho diferente: ${bad.join(", ")}`);
const newSha = {};
for (const f of toUpload) newSha[f.rel] = f.sha;
const overrides = { ...oldSha, ...newSha };
await writeServerFile(MANIFEST, JSON.stringify({ pack: idx.versionId, neoforge, updated: new Date().toISOString(), mods: [...desiredJars].sort(), overrides }, null, 1));
log(`\nServidor sincronizado com ${idx.name} ${idx.versionId}: ${desiredJars.size} mods conferidos.`);

if (has("--start") || (wasRunning && !has("--no-restart"))) { await api("POST", "/power", { signal: "start" }); log("Servidor ligando..."); }
fs.rmSync(work, { recursive: true, force: true });

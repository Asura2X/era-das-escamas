#!/usr/bin/env node
// Lê o console do servidor em tempo real (e, se quiser, liga/desliga antes).
//   BLAZE_API_KEY=... BLAZE_SERVER=... node console.mjs [segundos=60] [start|stop|restart]
// Imprime o histórico recente do console e depois o que chegar durante os segundos pedidos.
const KEY = process.env.BLAZE_API_KEY, SERVER = process.env.BLAZE_SERVER;
if (!KEY || !SERVER) { console.error("Defina BLAZE_API_KEY e BLAZE_SERVER."); process.exit(1); }
const segundos = Number(process.argv[2]) || 60;
const acao = process.argv[3];
const r = await fetch(`https://painel.blazebr.com/api/client/servers/${SERVER}/websocket`, { headers: { Authorization: `Bearer ${KEY}`, Accept: "application/json" } });
const { token, socket } = (await r.json()).data;
const ws = new WebSocket(socket, { headers: { Origin: "https://painel.blazebr.com" } });
const limpa = (s) => String(s).replace(/\x1b\[[0-9;?]*[A-Za-z]/g, "").replace(/\r/g, "");
ws.onopen = () => ws.send(JSON.stringify({ event: "auth", args: [token] }));
ws.onmessage = (m) => {
  const { event, args } = JSON.parse(m.data);
  if (event === "auth success") {
    ws.send(JSON.stringify({ event: "send logs", args: [null] }));
    if (acao) ws.send(JSON.stringify({ event: "set state", args: [acao] }));
  } else if (event === "console output" || event === "install output" || event === "daemon message") console.log(limpa(args[0]));
  else if (event === "status") console.log(`[estado] ${args[0]}`);
  else if (event === "token expiring") console.log("[token expirando]");
  else if (event === "jwt error") { console.error("Erro de autenticação no console:", args[0]); process.exit(2); }
};
ws.onerror = (e) => { console.error("Erro no websocket:", e.message || e.type); };
setTimeout(() => { ws.close(); process.exit(0); }, segundos * 1000);

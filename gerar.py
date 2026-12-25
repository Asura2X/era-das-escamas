"""Gera o site do Era das Escamas (GitHub Pages) a partir do pack.json.
Uso: python gerar.py   (grava index.html e como-instalar.html nesta pasta)
Nova versão: acrescente no topo de VERSOES e suba o .mrpack numa release 'v<versão>' no GitHub."""
import glob, html, json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
PACK = json.load(open(os.path.join(AQUI, "..", "packs", "era-das-escamas", "pack.json"), encoding="utf-8"))
REPO = "https://github.com/Asura2X/era-das-escamas"
def baixar(v): return f"{REPO}/releases/download/v{v}/era-das-escamas-{v}.mrpack"
def atualizador(v): return f"{REPO}/releases/download/v{v}/Atualizar-Era-das-Escamas.bat"   # nome sem espaços: o GitHub troca espaço por ponto

# versão, data, mods, tem .mrpack, tem atualizador, resumo, mudanças
VERSOES = [
 ("1.3.1", "25/12/2026", 192, True, True, "25 missões novas para os chefes da 1.3.0.", [
   "Novo capítulo no livro de missões (U): IX · Os Despertos, com 25 missões para os chefes do Legendary Monsters, do Bosses'Rise e do Aquamirae. Ele abre depois da missão do diamante.",
   "As dicas dizem onde cada chefe fica e, quase sempre, como fazer o olho que aponta para ele.",
   "Prêmios: XP, sacolas do capítulo, materiais dos chefes e tesouros lendários à escolha nas engrenagens douradas.",
   "As missões antigas não mudaram.",
 ]),
 ("1.3.0", "25/12/2026", 192, True, True, "Mais de 15 chefes novos, um bioma oceânico congelado e 26 atualizações.", [
   "Bosses'Rise: 5 chefes com arena própria (Ashlord, o Dragão Infernal; Skor, o Yeti; Sirok, o Verme da Areia; Helvar, o Cavaleiro do Submundo; e Nerakyss, o Kraken), cada um com armas ou armaduras próprias.",
   "Legendary Monsters: 12 chefes espalhados por Superfície, Nether e End, com armas, escudos e armaduras de habilidade própria.",
   "Aquamirae: o Labirinto de Gelo, um bioma de oceano congelado com navios piratas, criaturas do fundo do mar e a Capitã Cornelia.",
   "Cataclysm's Rise: olhos que apontam para as estruturas dos chefes do Bosses'Rise. Simply Swords: Cataclysm: 75 armas feitas com os metais do Cataclysm.",
   "Os chefes novos dão XP de chefe no menu de habilidades (K) e não podem ser capturados para fazendas de mobs.",
   "Teclas: as habilidades de elmo, peitoral e botas do Legendary Monsters usam Alt+1, Alt+2 e Alt+3, as mesmas do Cataclysm. Alt+N abre o Cinzel. A esquiva continua no R.",
   "26 mods atualizados, entre eles Iron's Spells, Sophisticated Storage, Supplementaries, Lootr, Environmental, Rechiseled (agora com cobre oxidado e encerado), Carry On e Fresh Animations.",
   "Textos novos traduzidos para português.",
   "Importante: servidor e jogadores precisam atualizar juntos. As estruturas novas só aparecem em áreas ainda não exploradas. Faça uma cópia do mundo antes.",
 ]),
 ("1.2.19", "25/12/2026", 186, True, True, "Neve e gelo derretem rápido quando o inverno acaba.", [
   "Fora do inverno, a neve e o gelo a céu aberto derretem em cerca de 1 minuto perto dos jogadores. Biomas nevados o ano todo continuam com neve, e biomas frios, como a taiga, só descongelam a partir do meio da primavera.",
   "Cuidado: camadas de neve e gelo comum usados em construções a céu aberto também derretem. Gelo compactado, gelo azul e bloco de neve não.",
 ]),
 ("1.2.18", "20/12/2026", 186, True, True, "Dinossauros comem carnes e peixes de outros mods; fim do conflito com o zoom.", [
   "Carnes e peixes de outros mods agora alimentam os dinossauros do Fossils, na mão e no alimentador: bichos do Ecological Replenishment Station, Oasis, Cataclysm, Critters, Ocean's Delight e presunto do Farmer's Delight.",
   "O atalho \"Ver Carregadores de Chunk\" não usa mais o C (que é o zoom). Quem já jogou a 1.2.17 precisa tirar essa tecla em Opções > Controles.",
 ]),
 ("1.2.17", "20/12/2026", 186, True, True, "Carregadores de Chunk: mantenha fazendas e bases funcionando.", [
   "Novo mod Chunk Loaders: blocos que mantêm chunks carregados mesmo sem ninguém por perto. O Único segura 1 chunk e os níveis Básico, Avançado e Supremo cobrem áreas maiores. Clique no bloco para escolher os chunks no mapa.",
   "Crafts: Básico com ferro, obsidiana e pérola do ender; Avançado com o Básico, ouro e pó de blaze; Supremo com o Avançado, diamante, redstone e olho do ender.",
   "Tudo traduzido para português.",
 ]),
 ("1.2.16", "20/12/2026", 185, True, True, "Estação do Modern Foundry faz tudo o que a bigorna faz.", [
   "A Estação do Modern Foundry (Tinkers) agora tem 5 espaços para itens, como a bigorna. Todas as habilidades, modificadores e ferramentas grandes podem ser feitos nela, e as estações já colocadas também ganham.",
   "Importante: servidor e jogadores precisam estar na mesma versão para usar a estação.",
   "Saíram da lista as receitas de bigorna que pediam metais que não existem no pack e apareciam sem os blocos de metal."]),
 ("1.2.15", "19/12/2026", 185, True, True, "Progresso do ovo visível e craft próprio para a Areia Densa.", [
   "Correção: a Dinopédia mostrava \"%s%\" no lugar da porcentagem do ovo e do embrião. Agora o número aparece.",
   "Areia Densa e areia suspeita não têm mais o mesmo craft: a Areia Densa agora é 2 areias + 2 quartzos e rende 2.",
   "Textos corrigidos no cofre e na gaiola do Supplementaries, no Iron's Spellbooks e no Cataclysm Spellbooks."]),
 ("1.2.14", "16/12/2026", 185, True, True, "Veinminer de volta, sem dano de queda grátis e muita tradução.", [
   "Veinminer: picaretas e machados voltam a minerar em veio no servidor (pedra, minérios, ardósia, troncos). Pedra luminosa, lanterna do mar, slime e mel agora vão até com a mão vazia.",
   "Correção: todo mundo estava sem dano de queda por causa do Anel de Voo. Agora só quem está com o anel fica protegido.",
   "O Anel de Voo não mostra mais as asinhas nas costas.",
   "Correção: lanterna no cinto não deixa mais um quadrado preto no inventário.",
   "Com o peitoral do Tinkers, cadeiras e máquinas do Fossils & Archeology voltam a funcionar com a mão vazia.",
   "Easy Mob Farm 50% mais rápida.",
   "Tradução do Rechiseled, do Tinkers e do Collective, e nomes de botões e abas encurtados para não ficarem sobrepostos."]),
 ("1.2.13", "16/12/2026", 185, True, True, "Mega Tocha: protege a base de monstros.", [
   "Novo mod: TorchMaster. A Mega Tocha impede que monstros hostis nasçam sozinhos num raio de 64 blocos (receita: 3 tochas, 2 diamantes, 2 troncos e 2 blocos de ouro).",
   "A Lâmpada do Medo faz o mesmo com animais passivos, como lulas e morcegos."]),
 ("1.2.12", "16/12/2026", 184, True, True, "Picarenxó até netherita e itens quebrados do Fetzi escondidos.", [
   "O Picarenxó do Tinkers não fica mais preso no nível Ouro: o nível vem do material (de cobalto, vai até netherita). Os que você já tem mudam sozinhos.",
   "Os itens roxo/preto do Fetzi's Displays (só enfeitavam a aba do criativo) saíram da lista de itens."]),
 ("1.2.11", "16/12/2026", 184, True, True, "Correção urgente: picaretas e machados voltaram a minerar.", [
   "Correção: desde a 1.2.10 as ferramentas do Tinkers (e picaretas e machados em geral) não quebravam pedra nem madeira direito. A causa era o mod Pedestal, que listava blocos inexistentes e fazia o jogo descartar a lista de blocos de picareta e machado.",
   "O mod Pedestal saiu do pack. Pedestais já colocados no mundo somem. O Fetzi's Displays continua para expor armas."]),
 ("1.2.10", "14/12/2026", 185, True, True, "Dia mais longo, noite de 6 minutos, expositores de armas e fim do puxão para trás.", [
   "Dia e noite: o dia agora dura cerca de 22 minutos e a noite cerca de 6 (mod Better Days). Dormir continua pulando a noite com um jogador só.",
   "Fim do puxão para trás no servidor ao andar rápido (montarias, voo ou internet engasgando): entrou o mod I'm Fast.",
   "Novos mods de exposição: Pedestal (item flutuando e girando) e Fetzi's Displays (suportes de katana, racks, redomas e suportes de parede), traduzidos para o português.",
   "Crafts ajustados para não repetir: pedestal = 1 bloco em cima de 3 deitados; martelo e moldura do Fetzi com desenho novo.",
   "Easy Mob Farm: aprimoramentos de velocidade mais fortes.",
   "Servidor: 5 Artifacts presos num barril depois da atualização do Relics voltaram a aparecer."]),
 ("1.2.9", "14/12/2026", 181, True, True, "Beautify: vasos suspensos, corda e mais decoração.", [
   "Novo mod Beautify (versão NeoForge ReFoxed): vasos suspensos com flores em modelo próprio, corda para pendurar os vasos (dá para escalar), pilhas de livros, persianas, quadros, lustres e lâmpadas.",
   "Crafts do Beautify ajustados para não repetir os de outros mods: pilha de livros = 3 livros deitados lado a lado; corda = 3 linhas na diagonal."]),
 ("1.2.8", "14/12/2026", 180, True, True, "Veinminer no clique direito funcionando e mais crafts repetidos corrigidos.", [
   "Veinminer no clique direito agora funciona: segurando a tecla do Veinminer, arar a terra, fazer caminho com a pá, descascar troncos, raspar cobre e tirar cera vão em cadeia.",
   "Handcrafted: os acabamentos de pilar agora são 2 colunas de 3 blocos com o meio vazio (dão 8), porque 3 blocos em pé é a laje vertical.",
   "SWEM: a fita de campeão vermelha voltou a ter receita (pepita de ouro em cima do desenho original)."]),
 ("1.2.7", "13/12/2026", 180, True, True, "Mods atualizados: Sodium, Sophisticated, JourneyMap, Supplementaries e mais 29.", [
   "33 mods atualizados para as versões mais novas (Sodium, Sodium Extra, Sophisticated Backpacks/Storage, JourneyMap, Supplementaries, Moonlight, EMF/ETF, Mystical Agriculture, REMI, Easy Mob Farm, Critters and Companions e outros).",
   "Novidades vindas dos mods: Melhoria de Dormir na mochila (Sophisticated), Fichários de Cartas do Nether e do End (Easy Mob Farm), novos itens e criaturas do Ecological Replenishment, Oricalco e livros tingíveis no Supplementaries.",
   "Luz dinâmica e lanterna no quadril atualizadas para a versão 2.0 (entrou a Sodium Options API). Textos novos traduzidos para o português."]),
 ("1.2.6", "12/12/2026", 179, True, True, "Veinminer no clique direito, crafts repetidos corrigidos e itens sem agrupar no EMI.", [
   "Veinminer no clique direito: segurando a tecla do Veinminer, arar a terra, fazer caminho com a pá, descascar troncos, raspar cobre e tirar cera vão em cadeia.",
   "Crafts que eram iguais entre mods foram ajustados (lençóis, rosetas, baias e bambolê do SWEM, flauta, prateleira, meias, barras de cobre, filé de peixe). Itens repetidos de mods diferentes viraram troca 1 por 1 na bancada (garrafa de leite, cookie de frutas, ladrilho de pedra, barras de ouro, piso de cozinha).",
   "EMI: os itens não ficam mais agrupados, já que agora tem a barra de categorias em cima."]),
 ("1.2.5", "11/12/2026", 179, True, True, "Veinminer em vidro e cana, vidro do Minecraft conectando e receita da Sai.", [
   "Veinminer: agora quebra de uma vez vidros e vidraças, cana-de-açúcar, cacto, alga, bambu e cipós. Plantações continuam só quando estão maduras.",
   "Vidro comum, vidro escuro, vidros tingidos e vidraças do Minecraft agora conectam as bordas como os do Connected Glass.",
   "Simply Swords: a Sai (ferro, ouro e diamante) ganhou receita nova (material em cima e dos lados, graveto no meio e embaixo), porque era igual à do cinzel do Rechiseled."]),
 ("1.2.4", "10/12/2026", 179, True, True, "Correções do Tinkers: machados, textura e Afiação até 10.", [
   "Tinkers: o machado com pá (Mattock) agora quebra rápido tudo que um machado quebra (antes só troncos); o Machado Largo quebra na velocidade normal e voltou a ter os 50 espaços de aprimoramento.",
   "Tinkers: aprimoramentos sem desenho para a ferramenta (ex.: Pressa e Sorte no machado com pá) não deixam mais a ferramenta roxa e preta.",
   "Tinkers: Afiação vai até o nível 10, com o mesmo +0,75 de dano por nível (+7,5 no máximo); o 1º nível gasta 1 espaço, os outros não."]),
 ("1.2.3", "10/12/2026", 179, True, True, "Correções: terminal do Tom's, Machado Largo, cobalto, Cristal da Lua e mobs sem roupa do Kawaii.", [
   "Terminal do Tom's Simple Storage organiza na ordem do inventário criativo (todas as ordenações, menos por quantidade).",
   "Tinkers: o Machado Largo quebra na velocidade normal (antes era 30% em tudo que não é tronco). Ferramentas de cobalto agora quebram o que exige netherita (ex.: mithril).",
   "Fantasy Armor: Cristal da Lua = 1 fragmento de ametista + 1 pó de pedra luminosa.",
   "Mobs não nascem mais vestidos com as roupas do Kawaii Dishes (vale para mundos novos; no servidor já foi ajustado)."]),
 ("1.2.2", "09/12/2026", 179, True, True, "Cavalos do SWEM e limpeza automática dos itens do chão.", [
   "Novo: Star Worm Equestrian (SWEM): cavalos novos com 18 pelagens, andaduras (passo, trote, galope), níveis, arreios, cercas, cocheiras e decoração de estábulo. Teclas só valem montado no cavalo dele: clique esquerdo / X / Caps Lock = mordida / coice / pisada, Ctrl acelera, R freia, voo com Espaço / Alt / vírgula. Textos que faltavam traduzidos.",
   "Novo: Pala's Item Clear: a cada 20 minutos os itens soltos no chão somem, com aviso no chat aos 60, 30 e 5 segundos. Itens limpos ficam 2 minutos em /palasitemclear bin.",
   "Quem hospeda o mundo precisa estar nesta versão."]),
 ("1.2.1", "09/12/2026", 177, True, True, "Shader padrão no Médio e Fantasy Armor feito com diamante.", [
   "Shader padrão: Complementary Reimagined no perfil Médio (quem já mexeu nas opções do shader escolhe Médio no menu). Saiu o Complementary Unbound.",
   "Fantasy Armor: as armaduras agora são feitas na Mesa de Ferraria com a peça de diamante, em vez da de netherite.",
   "Correções da 1.2.0: saiu o Reliquified L_Ender's Cataclysm, e o Ecological Replenishment Station não fecha mais o jogo junto com o Alex's Mobs."]),
 ("1.2.0", "08/12/2026", 177, True, True, "12 mods novos, 8 mods a menos, teclas novas e tudo em português.", [
   "Novos: Cosmetic Armor (armadura cosmética por cima da de verdade, ou esconder a armadura), Sodium Extra + Reese's Sodium Options (mais opções de vídeo, inclusive neblina), Ecological Replenishment Station (criaturas novas para montar), Fantasy Armor, Simply Swords, YUNG's Bridges, Vanilla Backport, Formations Nether, Connected Glass, Plushie Buddies, Enchanted Vertical Slabs e Trash Cans.",
   "Saíram: Comforts, Building Blueprint, Ecologics, Enhanced Celestials 2, Macaw's Bridges, spark, Cool Rain Reforged e Tread Lightly. Itens e blocos desses mods somem do mundo.",
   "Missões trocadas: A Primeira Noite (cama), Café de Viajante (espresso do Kawaii Dishes), Lajes em Pé (lajes verticais) e Vidraças sem Emendas (vidro do Connected Glass). O saco de dormir das sacolas virou cama.",
   "Teclas novas: montado nas criaturas do Ecological Replenishment Station, clique esquerdo / X / Caps Lock / R são as habilidades e Alt desce; Simply Swords usa Y (mão principal) e Shift+Y (mão secundária). A F7 ficou livre.",
   "Traduções em português dos mods novos (cerca de 3.500 textos).",
   "Pontes, estruturas do Nether e novidades do Vanilla Backport só aparecem em áreas ainda não exploradas. Quem hospeda o mundo precisa estar nesta versão."]),
 ("1.1.3", "07/12/2026", 173, True, True, "Sorte e Remendo do Tinkers funcionando, teclas dos amigos mantidas de verdade, Kawaii Dishes e fazendas mais rápidas.", [
   "Easy Mob Farm: cada aprimoramento de velocidade vale 5x mais. Fazenda no nível máximo com 4 aprimoramentos: de 2 minutos para cerca de 41 segundos por ciclo (golem: 3 ferros a cada ~41 s). Sem aprimoramento nada muda. Quem hospeda o mundo precisa estar atualizado.",
   "Novo mod: Kawaii Dishes (café, sorvetes, milkshakes, doces, máquina de café, liquidificador, aldeão barista e roupas/orelhas com efeitos).",
   "Tinkers: a Sorte agora aceita a pilha num espaço só, de blocos de lápis (5 por nível) ou de lápis solto (45 por nível); antes pedia 5 espaços e não dava para aplicar.",
   "Tinkers: o Remendo agora usa 2 espaços (bloco de diamante + 4 garrafas de experiência juntas).",
   "Atualizador: com Enter as teclas ficam mesmo; antes o Default Options trocava as que estavam no padrão do mod a cada abertura. Quem já perdeu teclas precisa refazer uma vez."]),
 ("1.1.2", "07/12/2026", 172, True, True, "Diamante e Esmeralda do Tinkers somando de verdade, lápis volta a dar Sorte e creepers sem quebrar blocos.", [
   "Tinkers: cada Diamante a mais soma durabilidade (+500), dano, velocidade de mineração e armadura, sem limite; antes só gastava o material.",
   "Tinkers: cada Esmeralda a mais também soma (durabilidade, conserto, resistência e dano), sem limite.",
   "Tinkers: lápis-lazúli volta a dar Sorte (5 blocos por nível, até o 5). O Matador de Illagers passou a usar blocos de esmeralda (5 por nível).",
   "Creepers não quebram mais blocos (a explosão ainda fere); os outros mobs continuam como antes."]),
 ("1.1.1", "07/12/2026", 171, True, True, "Dragão fica parado ao desmontar.", [
   "Corrigido: o dragão domado volta a ficar parado logo depois que o jogador desce, qualquer que seja a postura de antes. Quem hospeda o mundo precisa estar nesta versão."]),
 ("1.1.0", "07/12/2026", 171, True, True, "Busca do EMI consertada, dragões que respeitam os amigos e trocas sem trava.", [
   "Reliable EMI no lugar do EMI++: a busca de itens não volta mais a mostrar tudo sozinha, e os grupos de itens parecidos continuam (agora em português).",
   "Dragões domados não ferem mais outros jogadores nem os bichos com dono (cachorros, gatos, dragões dos amigos), nem quando alguém ataca o dono.",
   "Organizar o inventário, baús e mochilas segue a ordem do inventário criativo, como o antigo Inventory Profiles Next.",
   "Tinkers: os aprimoramentos que sumiam (Sorte, Autofundição, Ardente, Congelante, Repulsão, Acolchoado, Visão de longe e de perto) voltaram.",
   "Tinkers: Diamante, Esmeralda e Pressa (redstone) sobem sem limite; só o primeiro nível gasta espaço. Os outros aprimoramentos com níveis seguem com o limite normal.",
   "Tinkers: Sorte vai até o nível 5 (5 blocos de lápis por nível), e dá para subir a característica de um material com 4 itens dele (até o nível 3).",
   "Tinkers: novo aprimoramento Remendo (bloco de diamante + 4 garrafas de experiência), que conserta a ferramenta com experiência.",
   "Infinite Trading: as trocas dos aldeões e do mercador não trancam mais.",
   "Atualizador pergunta sobre as teclas: Enter mantém as suas (só as teclas novas vêm do pack), S volta todas as do pack."]),
 ("1.0.7", "06/12/2026", 169, True, True, "Correção das habilidades que não apareciam.", [
   "Corrigidas 8 habilidades que não apareciam na árvore (tecla K): Sorte do Minerador (como Fortuna), Saqueador (como Saque), Caçador de Chefes, Arqueiro, Domador de Dragões, Cavaleiro, Laço com o Dragão e Agricultor Místico."]),
 ("1.0.6", "06/12/2026", 169, True, True, "Missões mais perto e blocos de mods antigos viram pedra.", [
   "Missões reorganizadas em árvores compactas: cada missão fica perto da anterior, sem linhas compridas.",
   "Blocos naturais de mods que saíram (minérios do Silent Gear, fósseis e âmbar do Jurassic) viram pedra nas partes do mapa ainda não visitadas.",
   "Ore Renewal também espalha os blocos de fóssil, permafrost e rocha vulcânica do Fossils & Archeology nas áreas já exploradas.",
   "Menu próprio do Fossils & Archeology desligado; a tela inicial é a padrão do Minecraft."]),
 ("1.0.5", "05/12/2026", 169, True, True, "Tinkers de volta, recompensas novas e teleporte pelo mapa.", [
   "Tinkers' Construct (port) no lugar do Silent Gear, sem limite de melhorias; o capítulo A Forja foi refeito.",
   "Recompensas das missões refeitas: prêmio ligado ao tema de cada missão e sacolas que melhoram com a fase do jogo (Sacola, Bolsa, Baú, Arca e Relicário); chefes e marcos dão relíquias e tesouros lendários.",
   "Teleporte pelo JourneyMap para os waypoints, sem comandos (menos para os pontos de morte).",
   "Mapa compartilhado (JourneyMap Shared Maps): todos veem por onde os outros já passaram.",
   "18 habilidades novas e níveis até o 100 (1400 pontos no total).",
   "Easy Mob Farm (farm de mobs; chefes e dragões não podem ser capturados) e Ore Renewal (minérios novos em áreas já exploradas).",
   "Rechiseled no lugar do Chipped e Sophisticated Inventory Interactions no lugar do Inventory Profiles Next; saíram Building Wands e JER.",
   "Relics 0.12 e Reliquified Artifacts 1.0 (o nível das relíquias antigas pode voltar a zero).",
   "22 mods atualizados (JEI, Waystones, Curios, ModernFix, Sophisticated, EMF/ETF e outros) e lista de teclas completa.",
   "Atualizador mantém ligados o resource pack e o shader quando o arquivo deles muda de nome."]),
 ("1.0.4", "04/12/2026", 165, True, False, "Habilidades do Tyz's Skills e o primeiro atualizador.", [
   "Tyz's Skills no lugar do Project MMO: minerar, lutar, comer, explorar e criar animais dão XP; cada nível dá pontos de habilidade (tecla K).",
   "Missões reorganizadas: a primeira no centro e as outras em volta, uma linha por missão; recompensas em sacolas aleatórias.",
   "Saiu o Better Combat (as animações de ataque travavam o combate).",
   "Teclas do Cataclysm mudadas (M e Alt+1/2/3) para não brigar com zoom, magia e varinha.",
   "Visual Workbench e 3D Skin Layers.",
   "Primeira versão pelo Modrinth App, com o atualizador que mantém mundos e gráficos."]),
 ("1.0.3", "04/12/2026", 168, True, False, "Fósseis de volta e missões no FTB Quests.", [
   "Fossils & Archeology de volta (port para 1.21.1), com capítulo próprio de missões: escavação, DNA, ovos e a tumba de Anu.",
   "Missões trocadas para o FTB Quests (10 capítulos, mais de 200 missões).",
   "Alex's Mobs Continued; saíram Spawn e Aquaculture (animais repetidos).",
   "Toni's Immersive Lanterns, Controlling, Sit e Default Options.",
   "Correções de travamento ao entrar no mundo."]),
 ("1.0.2", "03/12/2026", 156, True, False, "Versão estável sem os fósseis.", [
   "Fossils & Archeology tirado por enquanto (ainda travava), junto com TerraBlender e More Hitboxes.",
   "Shaders mais leves (7 no total)."]),
 ("1.0.1", "03/12/2026", 159, False, False, "Fósseis e novos animais (só pelo CurseForge).", [
   "Primeira tentativa do Fossils & Archeology.",
   "Saiu o Jurassic Reborn.",
   "Entraram Environmental, Critters and Companions, Ecologics e WATUT.",
   "Radmin VPN no lugar do World Host para jogar junto.",
   "Esta versão só saiu como arquivo do CurseForge e não fica disponível aqui."]),
 ("1.0.0", "03/12/2026", 149, True, False, "O primeiro instalador.", [
   "A primeira versão do Era das Escamas passada para os amigos: dragões, dinossauros, magia, chefes e missões."]),
]

# destaques da página inicial: categoria -> [(slug, nome mostrado, o que faz)]
DESTAQUES = [
 ("Dragões e criaturas", [("book-of-dragons", "Book of Dragons", "dragões para achar, domar, montar e voar"),
   ("alexs-mobs-continued", "Alex's Mobs", "dezenas de animais novos"), ("critters-and-companions", "Critters and Companions", "bichinhos e companheiros"),
   ("easy-mob-farm", "Easy Mob Farm", "capture mobs e monte farms")]),
 ("Fósseis e arqueologia", [(None, "Fossils & Archeology", "DNA, ovos e dinossauros de volta à vida"),
   ("just-enough-archaeology", "Just Enough Archaeology", "o que cada escavação pode dar")]),
 ("Magia", [("irons-spells-n-spellbooks", "Iron's Spells 'n Spellbooks", "grimórios, pergaminhos e centenas de feitiços"),
   ("cataclysm-spellbooks", "Cataclysm: Spellbooks", "magias dos chefes do Cataclysm")]),
 ("Chefes e combate", [("l_enders-cataclysm", "L_Ender's Cataclysm", "chefes enormes e armaduras lendárias"),
   ("mowzies-mobs", "Mowzie's Mobs", "Frostmaw, Umvuthi e outros guardiões"), ("relics-mod", "Relics", "relíquias que sobem de nível"),
   ("artifacts", "Artifacts", "acessórios achados nas ruínas"), ("combat-roll", "Combat Roll", "esquiva com rolamento")]),
 ("Ferramentas e forja", [("hexa-tinkers-construct-unofficial-port", "Tinkers' Construct", "ferramentas montadas peça por peça, com fundição"),
   ("iron-furnaces", "Iron Furnaces", "fornalhas mais rápidas"), ("veinminer", "VeinMiner", "minere o veio inteiro de uma vez")]),
 ("Mundo e exploração", [("terralith", "Terralith", "biomas novos"), ("tectonic", "Tectonic", "montanhas e vales de verdade"),
   ("when-dungeons-arise", "When Dungeons Arise", "masmorras gigantes"), ("yungs-better-dungeons", "YUNG's Better", "estruturas vanilla refeitas"),
   ("waystones", "Waystones", "pedras de teletransporte"), ("journeymap", "JourneyMap", "mapa compartilhado com teleporte")]),
 ("Fazenda e cozinha", [("mystical-agriculture", "Mystical Agriculture", "plante minérios e essências"),
   ("farmers-delight", "Farmer's Delight", "pratos e cozinha completa"), ("serene-seasons", "Serene Seasons", "estações do ano")]),
 ("Construção e casa", [("rechiseled", "Rechiseled", "um cinzel com centenas de blocos"), ("macaws-furniture", "Macaw's", "telhados, janelas, portas e móveis"),
   ("handcrafted", "Handcrafted", "móveis aconchegantes"), ("effortless-building", "Effortless Building", "construa em linhas e paredes")]),
 ("Progressão", [(None, "FTB Quests", "mais de 200 missões em 10 capítulos"), ("tyzs-skills", "Tyz's Skills", "níveis e habilidades até o 100")]),
]

E = html.escape
url = {e["slug"]: e["url"] for e in PACK["entries"]}
mods = sorted(((e["name"], e["url"]) for e in PACK["entries"] if e["kind"] == "mod" and e.get("addedAs") != "dependency"),
              key=lambda m: m[0].lower())
mods += [("FTB Quests", "https://www.feed-the-beast.com/mods"), ("FTB Teams", "https://www.feed-the-beast.com/mods"),
         ("Fossils & Archeology (port 1.21.1)", None)]
mods.sort(key=lambda m: m[0].lower())
n_mods = sum(1 for e in PACK["entries"] if e["kind"] == "mod") + len(glob.glob(os.path.join(AQUI, "..", "packs", "era-das-escamas", "overrides", "mods", "*.jar")))   # + os jars que vão dentro do pack (FTB, F&A, SWEM, habilidades)
ATUAL = VERSOES[0]
import hashlib
CSS_V = hashlib.md5(open(os.path.join(AQUI, "estilo.css"), "rb").read()).hexdigest()[:8]   # muda o link quando o CSS muda: navegador não usa o antigo do cache
assert ATUAL[0] == PACK["version"], f"pack.json está na {PACK['version']}, o site na {ATUAL[0]}"

def topo(titulo, ativo):
    links = [("index.html", "Início"), ("index.html#versoes", "Versões"), ("como-instalar.html", "Como instalar")]
    nav = "".join(f'<a href="{h}"{" aria-current=\"page\"" if t == ativo else ""}>{t}</a>' for h, t in links)
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(titulo)}</title><meta name="description" content="Era das Escamas: modpack de Minecraft 1.21.1 com dragões, dinossauros, magia e missões.">
<link rel="stylesheet" href="estilo.css?v={CSS_V}"></head><body>
<header class="barra"><a class="marca" href="index.html">Era das Escamas</a><nav>{nav}</nav></header>
"""

FIM = '<footer><p>Era das Escamas · modpack de Minecraft 1.21.1 · NeoForge · feito para jogar com os amigos.</p><p>Os mods pertencem aos seus autores; os links levam às páginas oficiais.</p></footer></body></html>\n'

def botao_download(extra=""):
    v = ATUAL[0]
    return f"""<div class="baixar{extra}">
  <a class="btn" href="{baixar(v)}">Baixar a versão {v}</a>
  <a class="btn sec" href="{atualizador(v)}">Atualizador (para quem já tem)</a>
  <p class="nota">Minecraft 1.21.1 · NeoForge · {n_mods} mods · instale pelo Modrinth App. <a href="como-instalar.html">Como instalar</a></p>
</div>"""

cards = ""
for cat, itens in DESTAQUES:
    li = "".join(f'<li><a href="{url[s]}">{E(n)}</a> — {E(d)}</li>' if s else f"<li><strong>{E(n)}</strong> — {E(d)}</li>" for s, n, d in itens)
    cards += f'<article class="card"><h3>{E(cat)}</h3><ul>{li}</ul></article>'
lista = "".join(f'<li><a href="{u}">{E(n)}</a></li>' if u else f"<li>{E(n)}</li>" for n, u in mods)

versoes = ""
for i, (v, data, n, mr, atu, resumo, mud) in enumerate(VERSOES):
    links = []
    if mr: links.append(f'<a class="btn{"" if i == 0 else " sec"}" href="{baixar(v)}">Baixar {v}</a>')
    if atu: links.append(f'<a class="btn sec" href="{atualizador(v)}">Atualizador</a>')
    if not links: links.append('<span class="nota">Sem download (só saiu pelo CurseForge).</span>')
    selo = ' <span class="selo">— atual</span>' if i == 0 else ""
    versoes += f"""<article class="versao" id="v{v}"><h3>Versão {v}{selo}</h3><p class="data">{data} · {n} mods</p>
<p><strong>{E(resumo)}</strong></p><ul>{''.join(f'<li>{E(m)}</li>' for m in mud)}</ul><div class="links">{''.join(links)}</div></article>"""

index = topo("Era das Escamas — modpack de Minecraft", "Início") + f"""<main>
<section class="heroi">
  <h1>Era das Escamas</h1>
  <p class="lema">Você acorda numa praia, ao lado dos restos de um navio. Dragões voltaram aos penhascos, dinossauros esperam no âmbar e guardiões antigos acordaram sob a terra.</p>
  {botao_download()}
</section>

<section id="sobre"><h2>O modpack</h2>
<p>O Era das Escamas é um modpack de aventura para jogar com os amigos no Minecraft 1.21.1. A história segue o diário de um náufrago, o Cronista: cada capítulo das missões é uma parte do diário, do primeiro abrigo até a última página, quando todos os guardiões caem.</p>
<p>Você forja ferramentas peça por peça, planta minérios, encontra ninhos e doma o seu dragão, traz dinossauros de volta pelo DNA, aprende magia com grimórios e enfrenta chefes enormes. Cada nível dá pontos de habilidade, e não dá para ter tudo: escolha o seu caminho.</p>
</section>

<section id="tematica"><h2>A temática</h2>
<div class="grade">
  <article class="card"><h3>Escamas</h3><p>Dragões para domar e montar, dinossauros revividos e criaturas novas em todos os biomas.</p></article>
  <article class="card"><h3>Exploração</h3><p>Biomas novos, masmorras gigantes, cidades antigas e um mapa que todos compartilham.</p></article>
  <article class="card"><h3>Lendas</h3><p>Chefes, relíquias e magia: cada guardião derrotado é uma página a mais no diário.</p></article>
</div></section>

<section id="mods"><h2>Os mods</h2>
<p>São {n_mods} mods. Os principais:</p>
<div class="grade">{cards}</div>
<details><summary>Ver a lista completa ({len(mods)} mods principais, fora as bibliotecas)</summary><ul class="lista">{lista}</ul></details>
</section>

<section class="heroi fim"><h2>Pronto para a aventura?</h2>
  {botao_download()}
  <p><a class="seta" href="#versoes">Todas as versões e o que mudou em cada uma</a></p>
</section>

<section id="versoes"><h2>Versões</h2>
<p>Da mais nova para a primeira. Para atualizar sem perder os mundos, use o <a href="como-instalar.html#atualizar">atualizador</a>: não importe o .mrpack de novo.</p>
{versoes}
</section>
</main>""" + FIM

guia = topo("Como instalar — Era das Escamas", "Como instalar") + f"""<main class="estreito">
<h1>Como instalar</h1>
<section><h2>O que você precisa</h2><ul>
<li>Windows com pelo menos 16 GB de RAM (o ideal são 32 GB).</li>
<li>Uma placa de vídeo razoável (para os shaders) e uns 3 GB livres no disco.</li>
<li>O <a href="https://modrinth.com/app">Modrinth App</a> (grátis) e uma conta do Minecraft.</li></ul>
{botao_download()}</section>

<section><h2>Primeira vez</h2><ol>
<li>Instale e abra o Modrinth App. Entre com a sua conta da Microsoft (botão de conta, no canto de baixo).</li>
<li>Clique no <strong>+</strong> (Criar instância), na barra da esquerda, escolha <strong>Importar de arquivo</strong> e selecione o <code>era-das-escamas-{ATUAL[0]}.mrpack</code>. Ou dê dois cliques no .mrpack.</li>
<li>Espere instalar: ele baixa o Minecraft, o NeoForge e os mods sozinho.</li>
<li><strong>Ajuste a memória</strong> (senão o jogo trava): instância → engrenagem → <em>Java e memória</em> → memória personalizada:
  <ul><li>PC com 16 GB de RAM → 8192 MB</li><li>PC com 32 GB ou mais → 12288 MB</li></ul></li>
<li>Clique em <strong>Jogar</strong>. A primeira abertura demora de 5 a 10 minutos.</li></ol></section>

<section id="atualizar"><h2>Atualizando</h2><ol>
<li>Feche o jogo.</li>
<li>Baixe o <strong>Atualizar Era das Escamas.bat</strong>. Ele mesmo baixa a versão mais nova do .mrpack (precisa de internet).</li>
<li>Dê dois cliques no .bat. Se o Windows avisar, clique em <em>Mais informações</em> → <em>Executar assim mesmo</em>.</li>
<li>Espere aparecer <strong>Pronto!</strong> e aperte uma tecla.</li></ol>
<p>O atualizador <strong>mantém</strong>: mundos, prints, opções de vídeo, o shader escolhido e as opções dele, servidores salvos e o mapa do JourneyMap. As <strong>teclas</strong>: ele pergunta; aperte Enter para manter as suas (só as teclas novas vêm com o padrão do pack) ou S para voltar todas as do pack. Ele <strong>volta ao padrão do pack</strong> as configs dos mods, para todo mundo jogar igual. O que saiu do pack vai para a pasta <code>.modpack-lixeira</code> da instância.</p>
<p class="aviso">Não importe o .mrpack de novo para atualizar: isso cria uma instância nova, sem os seus mundos.</p></section>

<section><h2>Jogando juntos</h2><ul>
<li>Todos precisam estar na <strong>mesma versão</strong>.</li>
<li>Liguem o <a href="https://www.radmin-vpn.com/br/">Radmin VPN</a> na mesma rede.</li>
<li>Quem hospeda abre o mundo, aperta ESC e clica em <em>Abrir para LAN</em>. Os outros entram por Multijogador (o mundo aparece na lista, ou usem o IP do Radmin de quem hospeda + a porta que aparece no chat).</li></ul></section>

<section><h2>Teclas principais</h2><table>
<tr><th>Tecla</th><th>O que faz</th></tr>
<tr><td>U</td><td>Missões (comece por aqui!)</td></tr><tr><td>K</td><td>Habilidades</td></tr>
<tr><td>B</td><td>Mochila</td></tr><tr><td>G / H</td><td>Acessórios (Curios / Accessories)</td></tr>
<tr><td>V / Z</td><td>Lançar magia / roda de magias</td></tr><tr><td>R</td><td>Rolamento (esquiva)</td></tr>
<tr><td>C</td><td>Zoom</td></tr><tr><td>M · Alt+1/2/3</td><td>Habilidades da arma e da armadura do Cataclysm</td></tr>
<tr><td>Alt esquerdo</td><td>Segurar para minerar o veio inteiro</td></tr>
<tr><td>N · Ctrl+N</td><td>Lista de waypoints (teleporte) · criar waypoint</td></tr>
<tr><td>F4 · O</td><td>Liga/desliga os shaders · escolher shader</td></tr></table>
<p>No dragão: X = habilidade especial, botão esquerdo = sopro, Ctrl = correr, Shift = descer, I = inventário. Dinossauro voador: Espaço sobe, Alt desce.</p></section>

<section><h2>Se algo der errado</h2><ul>
<li><strong>Lento ou travando:</strong> aperte O e troque para um shader leve, ou F4 para desligar; depois diminua a distância de renderização.</li>
<li><strong>Fecha ao abrir:</strong> confira a memória (passo 4).</li>
<li><strong>Textos em inglês:</strong> Opções → Idioma → Português (Brasil).</li>
<li><strong>O atualizador não achou o perfil:</strong> instale pela primeira vez (importar o .mrpack) e use o atualizador nas próximas.</li>
<li><strong>Outro erro:</strong> mande o <code>latest.log</code> (instância → Abrir pasta → <code>logs</code>) para quem te passou o modpack.</li></ul></section>
</main>""" + FIM

for nome, txt in (("index.html", index), ("como-instalar.html", guia)):
    open(os.path.join(AQUI, nome), "w", encoding="utf-8", newline="\n").write(txt)
print("ok:", len(VERSOES), "versões,", n_mods, "mods,", len(mods), "na lista")

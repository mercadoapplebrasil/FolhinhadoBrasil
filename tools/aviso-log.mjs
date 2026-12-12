// Notificação automática: quando entra novidade em "O que mudou" (lista LOG do index.html), grava um aviso.json novo.
// O script de notificações (Apps Script) confere o aviso.json a cada 3 minutos e manda para quem ligou as notificações.
// Uso: node tools/aviso-log.mjs --app "Nome" --url "/#secao" [--so-com-fonte] [--iniciar]
//   --iniciar: só marca a novidade atual como já avisada (não notifica).
// Só avisa das 8h às 21h59 (Brasília) e novidade de até 2 dias; fora disso, a próxima execução avisa.
import fs from 'node:fs'; import vm from 'node:vm'; import crypto from 'node:crypto';
const arg = n => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : null; };
const APP = arg('--app') || 'Site', URL = arg('--url') || '/', SO_FONTE = process.argv.includes('--so-com-fonte'), INICIAR = process.argv.includes('--iniciar');
const html = fs.readFileSync('index.html', 'utf8');
const ini = html.search(/const LOG\s*=\s*\[/); if (ini < 0) { console.log('LOG não achado'); process.exit(0); }
let i = html.indexOf('[', ini), prof = 0, aspas = null, fim = -1;
for (let k = i; k < html.length; k++) { const c = html[k];
  if (aspas) { if (c === '\\') { k++; continue; } if (c === aspas) aspas = null; continue; }
  if (c === '"' || c === "'" || c === '`') { aspas = c; continue; }
  if (c === '[') prof++; else if (c === ']') { prof--; if (!prof) { fim = k; break; } } }
const LOG = vm.runInNewContext('(' + html.slice(i, fim + 1) + ')', {}, { timeout: 1000 });
const itens = LOG.filter(x => x && x.d && x.t && (!SO_FONTE || (x.f && x.f.length)));
if (!itens.length) process.exit(0);
const chave = x => crypto.createHash('sha1').update(x.d + '|' + (x.h || '') + '|' + x.t).digest('hex').slice(0, 12);
let atual = {}; try { atual = JSON.parse(fs.readFileSync('aviso.json', 'utf8')); } catch {}
const topo = chave(itens[0]);
// Além do topo, guarda as chaves já vistas e quantos itens há em cada data/hora: item com texto corrigido
// (mesma data e hora, mesma quantidade) não é novidade e não dispara a notificação de novo.
const slot = x => x.d + '|' + (x.h || '');
const conta = L => { const o = {}; for (const x of L) o[slot(x)] = (o[slot(x)] || 0) + 1; return o; };
const janela = itens.slice(0, 80), estado = { vistos: janela.map(chave), slots: conta(janela) };
if (atual.visto === topo) { console.log('Sem novidade.'); process.exit(0); }
const agora = new Date(Date.now() - 3 * 3600e3), hora = agora.getUTCHours(), hoje = agora.toISOString().slice(0, 10);
const grava = o => { fs.writeFileSync('aviso.json', JSON.stringify(o, null, 0) + '\n'); console.log('aviso.json:', o.id, o.texto); };
if (INICIAR || !atual.visto) { grava({ id: 'log-' + topo, titulo: APP, texto: itens[0].t, url: URL, tipo: 'novidade', visto: topo, ...estado }); process.exit(0); }
if (hora < 8 || hora >= 22) { console.log('Fora do horário (8h às 22h): avisa na próxima.'); process.exit(0); }
let novos = [];
if (Array.isArray(atual.vistos)) { const v = new Set(atual.vistos), s = atual.slots || {};
  novos = janela.filter(x => !v.has(chave(x)) && (estado.slots[slot(x)] || 0) > (s[slot(x)] || 0)); }
else for (const x of itens) { if (chave(x) === atual.visto) break; novos.push(x); }
const limite = new Date(Date.parse(hoje) - 2 * 864e5).toISOString().slice(0, 10);
const recentes = novos.filter(x => x.d >= limite);
if (!recentes.length) { grava({ ...atual, visto: topo, ...estado }); process.exit(0); }
let texto = ''; for (const x of recentes) { const t = (texto ? texto + ' · ' : '') + x.t; if (t.length > 170 && texto) break; texto = t; }
if (texto.length > 170) texto = texto.slice(0, 167).replace(/\s+\S*$/, '') + '…';
grava({ id: 'log-' + topo, titulo: APP, texto, url: URL, tipo: 'novidade', visto: topo, ...estado });

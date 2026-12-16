// Robô dos números da Folhinha (15/12/2026, pedido do Lucas): atualiza sozinho, sem IA, as listas USD, SELIC, IPCA12 e IBOV
// do index.html a partir da API oficial do Banco Central (SGS). Roda no GitHub (.github/workflows/numeros.yml).
// Regras: só acrescenta o que falta, nunca apaga nem reescreve o que já está; se o número vier estranho, não grava.
import fs from "node:fs";
const ARQ = "index.html";
const hoje = new Date();
const br = d => String(d.getUTCDate()).padStart(2, "0") + "/" + String(d.getUTCMonth() + 1).padStart(2, "0") + "/" + d.getUTCFullYear();
const iso = s => { const [d, m, a] = s.split("/"); return `${a}-${m}-${d}`; };
async function sgs(serie, dias) {
  const ini = new Date(hoje.getTime() - dias * 864e5);
  const u = `https://api.bcb.gov.br/dados/serie/bcdata.sgs.${serie}/dados?formato=json&dataInicial=${br(ini)}&dataFinal=${br(hoje)}`;
  for (let t = 0; t < 3; t++) {
    try {
      const r = await fetch(u, t === 1 ? { headers: { accept: "application/json", "user-agent": "Mozilla/5.0 (robo-folhinha)" } } : undefined);
      const tx = await r.text();
      if (r.ok && tx.trim()[0] !== "[") console.log(`SGS ${serie}: resposta que não é lista: ${tx.slice(0, 300).replace(/\s+/g, " ")}`);
      else if (r.ok) { const j = JSON.parse(tx); if (Array.isArray(j)) return j.map(x => [iso(x.data), Number(String(x.valor).replace(",", "."))]).filter(x => Number.isFinite(x[1])); }
      else console.log(`SGS ${serie}: HTTP ${r.status}`);
    } catch (e) { console.log(`SGS ${serie}: ${e.message}`); }
    await new Promise(r => setTimeout(r, 4000));
  }
  return null;
}
let html = fs.readFileSync(ARQ, "utf8");
const le = n => { const m = html.match(new RegExp("const " + n + "=(\\[.*?\\]);")); if (!m) throw new Error("lista " + n + " não encontrada"); return JSON.parse(m[1]); };
const grava = (n, L, casas) => {
  const t = "[" + L.map(([d, v]) => `["${d}",${casas == null ? v : v.toFixed(casas)}]`).join(",") + "]";
  html = html.replace(new RegExp("const " + n + "=\\[.*?\\];"), () => `const ${n}=${t};`);
};
const mudou = [];

// Dólar PTAX de venda (SGS 1): um par por dia útil, 4 casas.
{ const L = le("USD"), ult = L[L.length - 1], d = await sgs(1, 20);
  if (d) { let ant = ult[1], n = 0;
    for (const [dt, v] of d) { if (dt <= ult[0]) continue; if (v < 3 || v > 10 || Math.abs(v / ant - 1) > 0.08) { console.log("USD fora do esperado, ignorado:", dt, v); break; } L.push([dt, v]); ant = v; n++; }
    if (n) { grava("USD", L, 4); mudou.push(`dólar PTAX até ${L[L.length - 1][0]}`); } } }

// Meta Selic (SGS 432): um par só quando a meta muda, com a data do primeiro dia do valor novo.
{ const L = le("SELIC"), ult = L[L.length - 1], d = await sgs(432, 40);
  if (d) { let ant = ult[1], n = 0;
    for (const [dt, v] of d) { if (dt <= ult[0] || v === ant) continue; if (v < 2 || v > 30 || Math.abs(v - ant) > 1.5) { console.log("Selic fora do esperado, ignorada:", dt, v); break; } L.push([dt, v]); ant = v; n++; }
    if (n) { grava("SELIC", L); mudou.push(`Selic ${L[L.length - 1][1]}%`); } } }

// IPCA em 12 meses (SGS 13522): um par por mês, com a data do último dia do mês.
{ const L = le("IPCA12"), ult = L[L.length - 1], d = await sgs(13522, 120);
  if (d) { let n = 0;
    for (const [dt, v] of d) { const [a, m] = dt.split("-").map(Number); const fim = new Date(Date.UTC(a, m, 0)).toISOString().slice(0, 10);
      if (fim <= ult[0] || L.some(x => x[0] === fim)) continue; if (v < -5 || v > 30) { console.log("IPCA fora do esperado, ignorado:", fim, v); break; } L.push([fim, v]); n++; }
    if (n) { grava("IPCA12", L); mudou.push(`IPCA 12 meses até ${L[L.length - 1][0]}`); } } }

// Ibovespa (SGS 7): só usa se a série do BC bater com o que já está no site em pelo menos 3 dias; senão fica para a tarefa.
{ const L = le("IBOV"), ult = L[L.length - 1], d = await sgs(7, 30);
  if (d && d.length) { const mapa = new Map(L); let iguais = 0, comuns = 0;
    for (const [dt, v] of d) if (mapa.has(dt)) { comuns++; if (Math.abs(Math.round(v) - mapa.get(dt)) <= 1) iguais++; }
    if (comuns >= 3 && iguais === comuns) { let ant = ult[1], n = 0;
      for (const [dt, v] of d) { if (dt <= ult[0]) continue; const p = Math.round(v); if (p < 50000 || Math.abs(p / ant - 1) > 0.15) { console.log("Ibovespa fora do esperado, ignorado:", dt, p); break; } L.push([dt, p]); ant = p; n++; }
      if (n) { grava("IBOV", L); mudou.push(`Ibovespa até ${L[L.length - 1][0]}`); } }
    else console.log(`Ibovespa: série do BC não confere com o site (${iguais} de ${comuns} dias iguais); não mexi.`); }
  else console.log("Ibovespa: sem dados na série 7 do BC; não mexi."); }

// Confere que as quatro listas continuam válidas e em ordem antes de gravar.
for (const n of ["USD", "IBOV", "SELIC", "IPCA12"]) { const L = le(n); for (let i = 1; i < L.length; i++) if (L[i][0] <= L[i - 1][0]) throw new Error(n + " fora de ordem em " + L[i][0]); }
if (mudou.length) { fs.writeFileSync(ARQ, html); console.log("MUDOU: " + mudou.join("; ")); if (process.env.GITHUB_OUTPUT) fs.appendFileSync(process.env.GITHUB_OUTPUT, "mudou=" + mudou.join("; ") + "\n"); }
else console.log("Nada novo.");

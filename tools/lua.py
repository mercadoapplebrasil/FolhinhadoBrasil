#!/usr/bin/env python3
"""Lua cheia na Folhinha (29/12/2026, pedido do Vila). Gera, a partir das listas abaixo:
- lua-cheia/index.html (página para assinar, ligada só no menu) e lua-cheia/lua-cheia.ics;
- o bloco <!--lua-hoje--> do index.html, que aparece sozinho só nos dias de lua cheia.
Uso: python3 tools/lua.py. Fonte oficial: USNO (fases) e NASA (eclipses), em horário universal; aqui viram Brasília (UTC-3).
Todo fim de ano: acrescentar o ano seguinte em CHEIAS e em ECLIPSES. Não mudar o endereço do .ics (quem assinou perde)."""
import json, os, re, sys
from datetime import datetime, timedelta
sys.dont_write_bytecode = True
from paginas import RAIZ, SITE, pagina

USNO = 'https://aa.usno.navy.mil/calculated/moon/phases?year=2027'
NASA = 'https://eclipse.gsfc.nasa.gov/OH/OH2027.html'
VISITAS = r'''<script>/* Contagem de visitas: Cloudflare Web Analytics, sem cookie; só no domínio */
(function(){try{if(location.hostname.replace(/^www\./,"")!=="folhinhadobrasil.com.br")return;var s=document.createElement("script");s.defer=true;s.src="https://static.cloudflareinsights.com/beacon.min.js";s.setAttribute("data-cf-beacon",JSON.stringify({token:"c0a64f8b88d644c69c2b3dd3c0cb7ef9"}));document.head.appendChild(s)}catch(e){}})();</script>
'''
CONFERIDO = '20261229T051500Z'
CHEIAS = '''2027-01-22 12:17
2027-02-20 23:23
2027-03-22 10:44
2027-04-20 22:27
2027-05-20 10:59
2027-06-19 00:44
2027-07-18 15:45
2027-08-17 07:29
2027-09-15 23:03
2027-10-15 13:47
2027-11-14 03:26
2027-12-13 16:09'''
# por dia de Brasília; só os que dá para ver do Brasil (o de 18/07/2027 tem magnitude 0,001 e a Lua está abaixo do horizonte)
ECLIPSES = {
    '2027-02-20': 'Tem também um eclipse penumbral, das 18h12 às 22h13, com o ponto máximo às 20h13. A Lua só escurece de leve. No começo ela ainda não nasceu em boa parte do país.',
    '2027-08-17': 'Tem também um eclipse penumbral de madrugada, das 2h24 às 6h03, com o ponto máximo às 4h14. A Lua só escurece de leve.',
}
MES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
SEM = 'segunda-feira terça-feira quarta-feira quinta-feira sexta-feira sábado domingo'.split()


def luas():
    L = [datetime.strptime(x, '%Y-%m-%d %H:%M') for x in CHEIAS.splitlines()]
    for a, b in zip(L, L[1:]):
        if not 29.2 < (b - a).total_seconds() / 86400 < 29.9:
            sys.exit(f'ERRO: intervalo estranho entre {a} e {b}')
    L = [x - timedelta(hours=3) for x in L]
    if set(ECLIPSES) - {f'{x:%Y-%m-%d}' for x in L}:
        sys.exit('ERRO: eclipse fora de dia de lua cheia')
    return L


def hora(t):
    return f'{t.hour}h{t.minute:02d}'


def frase(t):
    return f'A Lua fica cheia às {hora(t)}, horário de Brasília.'


NOITE = 'À noite, ela nasce perto do pôr do sol e fica no céu até perto do amanhecer.'


def esc(t):
    return t.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')


def dobra(linha):
    partes, atual, tam = [], '', 0
    for c in linha:
        n = len(c.encode())
        if tam + n > 74:
            partes.append(atual); atual, tam = ' ', 1
        atual, tam = atual + c, tam + n
    return '\r\n'.join(partes + [atual])


def ics(L):
    s = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Folhinha do Brasil//Lua cheia//PT-BR', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
         'NAME:Lua cheia', 'X-WR-CALNAME:Lua cheia', 'X-WR-TIMEZONE:America/Sao_Paulo', 'X-WR-CALDESC:' + esc('Dias de lua cheia no Brasil, por Folhinha do Brasil.'),
         'REFRESH-INTERVAL;VALUE=DURATION:P1D', 'X-PUBLISHED-TTL:P1D']
    for t in L:
        d = f'{t:%Y-%m-%d}'
        txt = ' '.join(filter(None, [frase(t), NOITE, ECLIPSES.get(d)])) + '\nFontes: Observatório Naval dos EUA (USNO)' + (' e NASA' if d in ECLIPSES else '') + '.\n' + SITE + 'lua-cheia/'
        s += ['BEGIN:VEVENT', f'UID:lua-cheia-{d}@folhinhadobrasil.com.br', f'DTSTAMP:{CONFERIDO}', f'LAST-MODIFIED:{CONFERIDO}', f'DTSTART;VALUE=DATE:{t:%Y%m%d}',
              f'DTEND;VALUE=DATE:{t + timedelta(days=1):%Y%m%d}', 'SUMMARY:' + ('Lua cheia, com eclipse penumbral' if d in ECLIPSES else 'Lua cheia'),
              'DESCRIPTION:' + esc(txt), 'TRANSP:TRANSPARENT', 'END:VEVENT']
    return '\r\n'.join(map(dobra, s + ['END:VCALENDAR'])) + '\r\n'


def corpo(L):
    itens = '\n'.join(f'<li><b>{t.day} de {MES[t.month - 1]}</b>, {SEM[t.weekday()]}, às {hora(t)}' + ('. ' + ECLIPSES[f'{t:%Y-%m-%d}'] if f'{t:%Y-%m-%d}' in ECLIPSES else '') + '</li>' for t in L)
    return f'''<h1 class="disp">Lua cheia no Brasil</h1>
<p class="lead">Coloque as luas cheias de 2027 no calendário do seu celular.</p>
<a class="btn" href="webcal://folhinhadobrasil.com.br/lua-cheia/lua-cheia.ics">Assinar no iPhone</a>
<p><a href="https://calendar.google.com/calendar/r?cid=webcal%3A%2F%2Ffolhinhadobrasil.com.br%2Flua-cheia%2Flua-cheia.ics" target="_blank" rel="noopener">Google Agenda</a> · <a href="lua-cheia.ics" download="lua-cheia.ics">Baixar arquivo</a></p>
<p class="mute">No Android, se o Google Agenda não abrir a assinatura, faça pelo computador. O arquivo baixado não se atualiza.</p>
<div class="card">
<h2>Luas cheias de 2027</h2>
<ul>
{itens}
</ul>
<p class="mute">Horário de Brasília. Fontes: <a href="{USNO}" target="_blank" rel="noopener">Observatório Naval dos Estados Unidos (USNO)</a>, para as fases da Lua, e <a href="{NASA}" target="_blank" rel="noopener">NASA</a>, para os eclipses. Conferido em 29/12/2026.</p>
</div>'''


def bloco(L):
    dados = json.dumps({f'{t:%Y-%m-%d}': ' '.join(filter(None, [frase(t), NOITE, ECLIPSES.get(f'{t:%Y-%m-%d}')])) for t in L}, ensure_ascii=False, separators=(',', ':'))
    return '''<!--lua-hoje--><!-- gerado por tools/lua.py: não editar aqui -->
<style>.lua-h{display:flex;gap:14px;align-items:flex-start;background:var(--tint);border-radius:22px;padding:14px 16px;margin:14px 0}.lua-h svg{width:44px;height:44px;flex:none}.lua-h h3{margin:0 0 4px;font-size:20px;color:var(--green)}.lua-h p{margin:0}.lua-h a{display:inline-flex;align-items:center;min-height:44px;font-weight:800;color:var(--green)}</style>
<section class="wrap" id="lua-hoje" hidden><div class="lua-h"><svg viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="20" fill="#FFE9A8" stroke="#D9B64A" stroke-width="2"/><g fill="#EBCB77"><circle cx="15" cy="16" r="4"/><circle cx="28" cy="13" r="2.5"/><circle cx="27" cy="27" r="5"/><circle cx="14" cy="29" r="2.5"/></g></svg><div><h3 class="disp">Hoje é lua cheia no Brasil</h3><p id="lua-tx"></p><a href="/lua-cheia/">Próximas luas cheias</a></div></div></section>
<script>(function(){var L=''' + dados + ''',d;try{d=new Date().toLocaleDateString("en-CA",{timeZone:"America/Sao_Paulo"})}catch(e){return}if(L[d]){document.getElementById("lua-tx").textContent=L[d];document.getElementById("lua-hoje").hidden=false}})();</script>
<!--/lua-hoje-->'''


if __name__ == '__main__':
    L = luas()
    arq = os.path.join(RAIZ, 'index.html')
    h = open(arq, encoding='utf-8').read()
    novo, n = re.subn(r'<!--lua-hoje-->.*?<!--/lua-hoje-->', lambda m: bloco(L), h, flags=re.S)
    if n == 0:
        alvo = '<div class="semana" id="semana"></div></section>\n'
        if h.count(alvo) != 1:
            sys.exit('ERRO: não achei onde pôr o bloco no index.html')
        novo = h.replace(alvo, alvo + bloco(L) + '\n')
    elif n > 1:
        sys.exit('ERRO: bloco lua-hoje repetido')
    os.makedirs(os.path.join(RAIZ, 'lua-cheia'), exist_ok=True)
    open(os.path.join(RAIZ, 'lua-cheia', 'lua-cheia.ics'), 'wb').write(ics(L).encode())
    open(os.path.join(RAIZ, 'lua-cheia', 'index.html'), 'w', encoding='utf-8').write(
        pagina('Lua cheia em 2027: datas e horários no Brasil', 'As luas cheias de 2027 no horário de Brasília, com calendário para assinar no celular.', SITE + 'lua-cheia/', corpo(L)).replace('</body>', VISITAS + '</body>'))
    open(arq, 'w', encoding='utf-8').write(novo)
    print(f'OK: {len(L)} luas cheias')

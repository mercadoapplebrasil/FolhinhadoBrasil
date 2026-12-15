#!/usr/bin/env python3
"""Aplica o padrão dos sites do Vila (09/12/2026) no index.html da Folhinha do Brasil. Idempotente.

Por que existe: o index.html é espelho da página "Folhinha do Brasil" no Claude, e a tarefa agendada regrava
o arquivo a cada atualização. Este script devolve o padrão (ícones completos, tema claro/escuro com cor da barra,
link de pular, <main>, JSON-LD, contraste do verde, link de Privacidade). O espelhar.py chama este script depois de copiar.
  python3 tools/aplicar-padrao.py            aplica no index.html
  python3 tools/aplicar-padrao.py --json     imprime as trocas (antigo/novo) em JSON, para o edit_version da página original
As mesmas trocas valem nos dois lugares.
"""
import json, re, sys, os

SITE = 'https://folhinhadobrasil.com.br/'
DESC = 'As próximas datas do Brasil, contadas dia a dia: governo, Congresso e economia, com o placar das promessas de campanha e o dólar, a bolsa e os juros desde a eleição de 2026.'
LD = json.dumps({'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'Folhinha do Brasil', 'url': SITE, 'inLanguage': 'pt-BR', 'description': DESC},
                ensure_ascii=False, separators=(',', ':'))
CLARO, ESCURO = '#7dc9ff', '#081b41'   # cor do topo da página em cada tema (a barra do navegador acompanha)

HEAD_NOVO = f'''<meta property="og:image:alt" content="Folhinha do Brasil: as próximas datas do Brasil, contadas dia a dia">
<meta name="twitter:title" content="Folhinha do Brasil">
<meta name="twitter:description" content="{DESC}">
<meta name="twitter:image" content="{SITE}og.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="icon" href="{SITE}favicon.ico" sizes="any">
<link rel="icon" href="{SITE}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{SITE}favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="{SITE}apple-touch-icon.png" sizes="180x180">
<link rel="manifest" href="{SITE}manifest.webmanifest">
<script type="application/ld+json">{LD}</script>
<script>try{{var t=localStorage.getItem("folhinha-tema");if(t==="dark"||t==="light")document.documentElement.setAttribute("data-theme",t);var m=document.querySelector('meta[name="theme-color"]');if(m)m.content=t==="dark"?"{ESCURO}":"{CLARO}"}}catch(e){{}}</script>'''

CSS_NOVO = '''.pular{position:absolute;left:12px;top:-80px;z-index:99999;background:#fff;color:#111;padding:10px 16px;border-radius:10px;font:600 15px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;text-decoration:none;box-shadow:0 4px 18px rgba(0,0,0,.35)}.pular:focus{top:12px;outline:3px solid #1a73e8}
#bt-tema .sol{display:none}:root[data-theme=dark] #bt-tema .lua{display:none}:root[data-theme=dark] #bt-tema .sol{display:block}
.foot p.foot-l{padding:0 0 30px;margin-top:-14px}.foot-l a{color:#fff;font-weight:700}
</style>
</head>
<body>
<a class="pular" href="#conteudo">Ir para o conteúdo</a>'''

BOTAO_NOVO = ('<button type="button" id="bt-tema" aria-label="Mudar para o modo escuro" aria-pressed="false" title="Modo claro ou escuro">'
 '<svg class="lua" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z"/></svg>'
 '<svg class="sol" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>')

JS_NOVO = f'''{{const bt=document.getElementById("bt-tema"),rz=document.documentElement,mt=document.querySelector('meta[name="theme-color"]');
const rotulo=()=>{{const e=rz.getAttribute("data-theme")==="dark";bt.setAttribute("aria-label",e?"Mudar para o modo claro":"Mudar para o modo escuro");bt.setAttribute("aria-pressed",e?"true":"false");if(mt)mt.content=e?"{ESCURO}":"{CLARO}"}};
bt.addEventListener("click",()=>{{const d=rz.getAttribute("data-theme")==="dark"?"light":"dark";rz.setAttribute("data-theme",d);try{{localStorage.setItem("folhinha-tema",d)}}catch(_){{}}rotulo()}});
rotulo()}}'''


CREDITO = 'Site feito pela <a href="https://jcledmidia.com.br/" rel="noopener">JC Mídia</a> · '
AVISOS = []   # trechos que não foram achados: o resto do padrão é aplicado mesmo assim


SECOES_CFG = '#novidades,#governo,#congresso,#stf,#numeros,#mercado:fechada,#juros:fechada,#promessas,#caminho,#outros'
SECOES_ANCORA = 'Privacidade</a></p></div></footer>'


def secoes_tag():
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'secoes.js'), encoding='utf-8').read()
    js = js[js.index('(function'):].strip()
    return '<script data-chave="inicio" data-secoes="%s">\n%s\n</script>' % (SECOES_CFG, js)


SAUDACAO = ('try{h=+new Intl.DateTimeFormat("pt-BR",{timeZone:"America/Sao_Paulo",hour:"2-digit",hourCycle:"h23"}).format(new Date());}catch(e){}\n'
            '  document.getElementById("ola").textContent=h<12?"Bom dia!":h<18?"Boa tarde!":"Boa noite!";')


AGORA_BR = ('const agoraBR=()=>{try{const d=new Date(new Date().toLocaleString("en-US",{timeZone:"America/Sao_Paulo"}));if(!isNaN(d))return d;}catch(e){}return new Date();};\n')


def trocas(h):
    """Lista de (antigo, novo) que faltam em h; cada antigo aparece uma vez."""
    out = []
    AVISOS.clear()

    def add(antigo, novo, marca):
        if marca in h:
            return
        if h.count(antigo) != 1:
            AVISOS.append('trecho não achado exatamente uma vez (%d): %s' % (h.count(antigo), antigo[:80]))
            return
        out.append((antigo, novo))

    # 1) verde de texto mais escuro no claro: #00843d dava 4,32:1 sobre o fundo claro dos chips; #00702f dá mais de 5:1
    add('--green:#00843d;--field:#00843d;', '--green:#00702f;--field:#00843d;', '--green:#00702f;')
    # 2) cabeçalho: ícones completos, twitter, JSON-LD, tema inicial com cor da barra
    m = re.search(r'<link rel="icon" href="data:image/svg\+xml[^\n]*\n<link rel="apple-touch-icon" href="icone\.png">\n<script>try\{var t=localStorage\.getItem\("folhinha-tema"\);[^\n]*</script>', h)
    if 'rel="manifest"' not in h:
        if not m:
            AVISOS.append('bloco do cabeçalho não achado')
        else:
            out.append((m.group(0), HEAD_NOVO))
    add('<meta name="theme-color" content="#00843d">', '<meta name="theme-color" content="%s">' % CLARO, 'content="%s">' % CLARO)
    # 3) CSS do link de pular, troca de ícone do tema e link do rodapé; link de pular no começo do corpo
    add('</style>\n</head>\n<body>', CSS_NOVO, '.pular{')
    # 4) botão de tema com os dois ícones
    m = re.search(r'<button type="button" id="bt-tema".*?</button>', h)
    if 'class="lua"' not in h and m:
        out.append((m.group(0), BOTAO_NOVO))
    # 5) <main> em volta do conteúdo (a lista vira div para não ter dois main)
    add('<section class="wrap"><div class="hero" id="hero" aria-live="polite"></div></section>',
        '<main id="conteudo">\n<section class="wrap"><div class="hero" id="hero" aria-live="polite"></div></section>', '<main id="conteudo">')
    add('<main class="wrap" id="lista"></main>', '<div class="wrap" id="lista"></div>', '<div class="wrap" id="lista"></div>')
    add('<footer class="foot">', '</main>\n<footer class="foot">', '</main>\n<footer class="foot">')
    add('sem ligação com governo ou partidos.</p></div></footer>',
        'sem ligação com governo ou partidos.</p><p class="foot-l"><a href="%sprivacidade/">Privacidade</a></p></div></footer>' % SITE, 'privacidade/">Privacidade')
    # 6) botão de tema: rótulo dinâmico, aria-pressed e cor da barra do navegador
    m = re.search(r'document\.getElementById\("bt-tema"\)\.addEventListener\("click",\(\)=>\{\n[^\n]*\n[^\n]*\n[^\n]*\n\}\);', h)
    if 'const rotulo=' not in h:
        if not m:
            AVISOS.append('script do botão de tema não achado')
        else:
            out.append((m.group(0), JS_NOVO))
    # 7) seções que abrem e fecham (09/12/2026)
    add(SECOES_ANCORA, SECOES_ANCORA + '\n' + secoes_tag(), 'data-secoes=')
    # 9) crédito "Site feito pela JC Mídia" no rodapé (10/12/2026)
    add('partidos.&nbsp;· Versão 1.0', 'partidos.&nbsp;· %sVersão 1.0' % CREDITO, 'jcledmidia.com.br')
    # 10) cartões padrão dos outros sites em "Acompanhe também" (10/12/2026); bloco em tools/cartoes.html (gerado pelo cartoes_sites.py)
    if '<!--sc-->' not in h:
        try:
            cart = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cartoes.html'), encoding='utf-8').read()
            i = h.find('id="outros"')
            m = re.compile(r'<div class="sites">.*?</div>', re.S).search(h, i) if i >= 0 else None
            if m:
                out.append((m.group(0), cart))
            else:
                AVISOS.append('cartões de Acompanhe também não achados')
        except OSError:
            AVISOS.append('tools/cartoes.html não achado')
    # 11) hora de Brasília no topo (10/12/2026); bloco em tools/hora.html (gerado pelo hora_br.py)
    try:
        hb = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hora.html'), encoding='utf-8').read()
        add('</body>', hb + '</body>', '<!--hora-->')
    except OSError:
        AVISOS.append('tools/hora.html não achado')
    # 12) saudação pela hora de Brasília, com "Bom dia" desde a meia-noite, junto com a data (10/12/2026)
    add('function greet(){\n  const h=new Date().getHours();\n  document.getElementById("ola").textContent=h>=5&&h<12?"Bom dia!":h>=12&&h<18?"Boa tarde!":"Boa noite!";',
        'function greet(){\n  let h=new Date().getHours();\n  ' + SAUDACAO, 'hourCycle:"h23"')
    # 13) "hoje" pelo calendário de Brasília (10/12/2026): a data, as contagens e a virada do dia não dependem do fuso do aparelho
    add('function greet(){', AGORA_BR + 'function greet(){', 'const agoraBR=')
    for antigo in ('const t=new Date(),T=DN(', 'const t=new Date();\n  h+=`<div class="mo"', 'const t=new Date(),y0=',
                   'const t=new Date();\n  for(let k=1', 'const t=new Date(),dT=', 'const check=()=>{const t=new Date();'):
        add(antigo, antigo.replace('new Date()', 'agoraBR()'), antigo.replace('new Date()', 'agoraBR()'))
    # 14) menu ☰ igual ao da Lotérica (10/12/2026); bloco em tools/menu.html (gerado pelo menu_lateral.py). Vem antes das notificações:
    #     o item "Notificações" entra na gaveta quando o painel monta
    try:
        mn = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'menu.html'), encoding='utf-8').read()
        anc = '<!--ntfcfg-->' if '<!--ntfcfg-->' in h else '</body>'
        add(anc, mn + anc, '<!--mnl-->')
    except OSError:
        AVISOS.append('tools/menu.html não achado')
    # 15) frase de missão logo no topo (10/12/2026): quem abre o site entende para que ele serve. Texto em tools/missao.html (gerado pelo missao.py)
    try:
        mi = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'missao.html'), encoding='utf-8').read()
        add('</main>', mi + '\n</main>', '<!--missao-->')  # 14/12/2026: o Lucas pediu a frase lá embaixo, não no topo
    except OSError:
        AVISOS.append('tools/missao.html não achado')
    # 16) extras.js (10/12/2026): sons curtos, "Compartilhar o site" no menu e página sempre nova no web app
    add('</body>', '<!--xtr--><script src="/extras.js?v=6" defer></script>' + '\n</body>', '/extras.js')
    # 8) notificações (10/12/2026): sino no topo e painel; o bloco fica em tools/notificacoes.html (gerado pelo ntfcfg.py)
    try:
        bloco = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'notificacoes.html'), encoding='utf-8').read()
        add('</body>', bloco + '</body>', '<!--ntfcfg-->')
    except OSError:
        AVISOS.append('tools/notificacoes.html não achado')
    return out


if __name__ == '__main__':
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')
    h = open(p, encoding='utf-8').read()
    t = trocas(h)
    for a in AVISOS:
        print('aviso:', a, file=sys.stderr)
    if '--json' in sys.argv:
        print(json.dumps([{'old_text': a, 'new_text': b} for a, b in t], ensure_ascii=False))
        sys.exit(0)
    for a, b in t:
        h = h.replace(a, b, 1)
    open(p, 'w', encoding='utf-8').write(h)
    print('trocas aplicadas: %d%s' % (len(t), '' if t else ' (já estava no padrão)'))

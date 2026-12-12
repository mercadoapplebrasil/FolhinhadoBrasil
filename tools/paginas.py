#!/usr/bin/env python3
"""Gera as páginas de apoio da Folhinha do Brasil: 404.html e privacidade/index.html (mesmo visual do index.html).
Uso: python3 tools/paginas.py     (rode na raiz do repositório)
O index.html NÃO é gerado aqui: ele vem da página original no Claude (ver README.md e tools/aplicar-padrao.py)."""
import json, os

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SITE = 'https://folhinhadobrasil.com.br/'
CLARO, ESCURO = '#7dc9ff', '#081b41'

CSS = '''
:root{color-scheme:light;--bg:#fff;--ink:#12261a;--mute:#4f6657;--line:#d8e8dc;--green:#00702f;--field:#00843d;--deep:#00602c;--blue:#1d4ed8;--tint:#e9f6ed;--sky1:#7cc8ff;--sky2:#c4e8ff;--skyink:#0b2416}
:root[data-theme=dark]{color-scheme:dark;--bg:#0c1a12;--ink:#e9f5ec;--mute:#a7c1ae;--line:#23402c;--green:#4fd37f;--field:#0f6b35;--deep:#0a4d26;--blue:#8ab4ff;--tint:#14301e;--sky1:#081a40;--sky2:#173a78;--skyink:#fff}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
html{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}
body{background:var(--bg);color:var(--ink);font:16px/1.6 Nunito,"Segoe UI",Arial,sans-serif;overflow-x:clip;min-height:100vh;display:flex;flex-direction:column}
a{color:inherit}
a:focus-visible,button:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.wrap{max-width:760px;margin:0 auto;width:100%;padding-left:max(16px,4vw);padding-right:max(16px,4vw)}
.disp{font-family:"Baloo 2",Nunito,Arial,sans-serif;font-weight:800;line-height:1.05}
.faixa{background:linear-gradient(180deg,var(--sky1),var(--sky2));color:var(--skyink)}
.top{display:flex;align-items:center;justify-content:space-between;gap:12px;padding-block:18px}
.marca{font-size:30px;text-decoration:none}
.tools button{width:44px;height:44px;padding:0;border-radius:50%;border:2px solid color-mix(in srgb,var(--skyink) 30%,transparent);background:color-mix(in srgb,var(--bg) 75%,transparent);color:var(--skyink);display:grid;place-items:center;cursor:pointer}
.tools svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
#bt-tema .sol{display:none}:root[data-theme=dark] #bt-tema .lua{display:none}:root[data-theme=dark] #bt-tema .sol{display:block}
.pular{position:absolute;left:12px;top:-80px;z-index:99999;background:#fff;color:#111;padding:10px 16px;border-radius:10px;font:600 15px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;text-decoration:none;box-shadow:0 4px 18px rgba(0,0,0,.35)}.pular:focus{top:12px;outline:3px solid #1a73e8}
main{flex:1;padding-block:14px 40px}
h1{font-size:clamp(36px,8vw,52px);margin:14px 0 10px;color:var(--green)}
h2{font-size:22px;margin:0 0 8px;font-family:"Baloo 2",Nunito,Arial,sans-serif;font-weight:800}
.lead{font-size:18px;margin:0 0 6px}
p,li{max-width:68ch}
ul{padding-left:1.15em}li{margin:7px 0}
.card{background:var(--tint);border-radius:22px;padding:16px 18px 18px;margin-top:16px}
.btn{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;border-radius:999px;background:var(--green);color:var(--bg);font-weight:800;text-decoration:none;margin-top:12px}
.mute{color:var(--mute);font-size:14px}
footer{background:var(--field);color:#fff;padding-block:14px 18px}
footer p{margin:0 0 6px;font-size:13px;line-height:1.5;max-width:82ch}
footer a{font-weight:700;color:#fff}
@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important;animation:none!important}}
'''

SOL = '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>'
LUA = '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z"/>'
INI = f'''try{{var t=localStorage.getItem("folhinha-tema");if(t==="dark"||t==="light")document.documentElement.setAttribute("data-theme",t);var m=document.querySelector('meta[name="theme-color"]');if(m)m.content=t==="dark"?"{ESCURO}":"{CLARO}"}}catch(e){{}}'''
JS = f'''(function(){{var b=document.getElementById("bt-tema"),r=document.documentElement,m=document.querySelector('meta[name="theme-color"]');function rot(){{var e=r.getAttribute("data-theme")==="dark";b.setAttribute("aria-label",e?"Mudar para o modo claro":"Mudar para o modo escuro");b.setAttribute("aria-pressed",e?"true":"false");if(m)m.content=e?"{ESCURO}":"{CLARO}"}}b.addEventListener("click",function(){{var n=r.getAttribute("data-theme")==="dark"?"light":"dark";r.setAttribute("data-theme",n);try{{localStorage.setItem("folhinha-tema",n)}}catch(e){{}}rot()}});rot()}})();'''


def pagina(titulo, descricao, canonico, corpo):
    indexar = ('<link rel="canonical" href="%s">\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="Folhinha do Brasil">\n<meta property="og:locale" content="pt_BR">\n'
               '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n<meta property="og:url" content="%s">\n'
               '<meta property="og:image" content="%sog.png">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
               '<meta property="og:image:alt" content="Folhinha do Brasil: as próximas datas do Brasil, contadas dia a dia">\n<meta name="twitter:card" content="summary_large_image">\n'
               '<meta name="twitter:title" content="%s">\n<meta name="twitter:description" content="%s">\n<meta name="twitter:image" content="%sog.png">'
               % (canonico, titulo, descricao, canonico, SITE, titulo, descricao, SITE)) if canonico else '<meta name="robots" content="noindex">'
    if canonico:
        indexar += '\n<script type="application/ld+json">%s</script>' % json.dumps({'@context': 'https://schema.org', '@type': 'WebPage', 'name': titulo, 'description': descricao, 'url': canonico, 'inLanguage': 'pt-BR', 'isPartOf': {'@type': 'WebSite', 'name': 'Folhinha do Brasil', 'url': SITE}}, ensure_ascii=False, separators=(',', ':'))
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{titulo}</title>
<meta name="description" content="{descricao}">
<meta name="theme-color" content="{CLARO}">
{indexar}
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="Folhinha">
<script>{INI}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@600..800&family=Nunito:wght@400..800&display=swap">
<style>{CSS}</style>
</head>
<body>
<a class="pular" href="#conteudo">Ir para o conteúdo</a>
<header class="faixa"><div class="wrap top">
  <a class="marca disp" href="/" aria-label="Folhinha do Brasil, página inicial">Folhinha do Brasil</a>
  <div class="tools"><button type="button" id="bt-tema" aria-label="Mudar para o modo escuro" aria-pressed="false" title="Modo claro ou escuro"><svg class="lua" viewBox="0 0 24 24" aria-hidden="true">{LUA}</svg><svg class="sol" viewBox="0 0 24 24" aria-hidden="true">{SOL}</svg></button></div>
</div></header>
<main id="conteudo"><div class="wrap">
{corpo}
</div></main>
<footer><div class="wrap">
  <p>A Folhinha do Brasil é um site independente, sem ligação com governo ou partidos.</p>
  <p><a href="/">Página inicial</a> · <a href="/privacidade/">Privacidade</a></p>
</div></footer>
<script>{JS}</script>
</body>
</html>
'''


PRIV = '''<h1 class="disp">Privacidade</h1>
<p class="lead">A Folhinha do Brasil não pede cadastro, não tem formulário, não usa cookies de rastreamento nem anúncios. O site não guarda dados pessoais de ninguém.</p>
<div class="card">
<h2>O que fica no seu navegador</h2>
<p>Só preferências e dados de tela, guardados no seu aparelho: o tema (claro ou escuro), o assunto que você escolheu no filtro da lista de datas, quais seções você deixou abertas ou fechadas, se você pausou a faixa de cotações e as cotações do dólar do dia, para o gráfico não recomeçar do zero. Nada disso é enviado para ninguém. Para apagar, limpe os dados do site nas configurações do navegador.</p>
<p>A contagem de dias usa o calendário de Brasília, calculado no seu aparelho. Nada disso sai dele.</p>
</div>
<div class="card">
<h2>Notificações (opcional)</h2>
<p>Só começam se você tocar em ativar, em Menu › Notificações. Elas avisam sobre o que mudou nas datas, nas votações e nas promessas. Para entregar, o seu navegador manda ao serviço do site (um script do Google Apps Script) o endereço de entrega do aparelho e os tipos que você escolheu; as escolhas ficam guardadas também no seu aparelho. Não guardamos nome, telefone, e-mail nem localização. Para parar, toque em Desligar neste aparelho, no mesmo lugar.</p>
</div>
<div class="card">
<h2>Serviços de terceiros</h2>
<ul>
<li><b>Hospedagem:</b> o site fica no GitHub Pages. Como em qualquer hospedagem, o GitHub recebe seu endereço IP e dados técnicos do acesso (a página pedida e o navegador).</li><li><b>Contagem de visitas:</b> o site usa o Cloudflare Web Analytics para contar visitas, páginas abertas e de onde o acesso veio. Ele não usa cookies e não identifica quem você é; a Cloudflare recebe seu endereço IP e dados técnicos do acesso.</li>
<li><b>Cotações:</b> o dólar e o euro ao vivo vêm da AwesomeAPI e o fechamento oficial vem do Banco Central. Os dois recebem seu endereço IP quando a página busca os números.</li>
<li><b>Fontes de letra:</b> vêm do Google Fonts, então o Google recebe seu endereço IP quando a fonte é carregada.</li>
<li><b>WhatsApp:</b> o botão "Compartilhar no WhatsApp" só abre o aplicativo com o link do site quando você toca nele. O que acontece depois segue as regras do WhatsApp.</li>
<li><b>Links:</b> as notícias e as fontes oficiais citadas levam a outros sites, que têm regras próprias.</li>
</ul>
</div>
<div class="card">
<h2>Seus dados</h2>
<p>Como o site não coleta dados pessoais, não há dados seus guardados aqui para consultar, corrigir ou apagar. O que existe fica no seu navegador, e você controla.</p>
<p class="mute">Texto atualizado em dezembro de 2026.</p>
</div>'''

E404 = '''<h1 class="disp">Página não encontrada</h1>
<p class="lead">Esse endereço não existe na Folhinha do Brasil. Ele pode ter mudado ou ter sido digitado errado.</p>
<a class="btn" href="/">Ver as próximas datas</a>'''

if __name__ == '__main__':
    os.makedirs(os.path.join(RAIZ, 'privacidade'), exist_ok=True)
    open(os.path.join(RAIZ, 'privacidade', 'index.html'), 'w', encoding='utf-8').write(
        pagina('Privacidade | Folhinha do Brasil', 'O que a Folhinha do Brasil guarda no seu navegador, quais serviços de terceiros ela usa e o que muda para você.', SITE + 'privacidade/', PRIV))
    open(os.path.join(RAIZ, '404.html'), 'w', encoding='utf-8').write(
        pagina('Página não encontrada | Folhinha do Brasil', 'Página não encontrada na Folhinha do Brasil.', None, E404))
    print('privacidade/index.html e 404.html gerados')

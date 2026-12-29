# Folhinha do Brasil — folhinhadobrasil.com.br

Site de uma página só: as próximas datas do Brasil contadas dia a dia, o placar das
promessas de campanha, o andamento das propostas no Congresso, os ministros do novo
governo e os gráficos do dólar, da bolsa, dos juros e da inflação desde a eleição de 2026.

## Arquivos

- `index.html` — o site inteiro (HTML, estilo e script num arquivo só).
- `og.png` — imagem que aparece quando o link é compartilhado (1200×630).
- `apple-touch-icon.png`, `favicon.ico`, `favicon.svg`, `favicon-32.png`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` e `manifest.webmanifest` — ícones e instalação na Tela de Início. (`icone.png` é o ícone antigo, sem uso.)
- `404.html` e `privacidade/index.html` — páginas de apoio, geradas por `tools/paginas.py` (o texto muda lá).
- `ROADMAP.md` — o que já foi feito e o que vem a seguir. `google5dd4744fd3b29297.html` verifica o Search Console (não apagar).
- `CNAME` — domínio do GitHub Pages.
- `robots.txt` e `sitemap.xml` — para o Google.
- `.nojekyll` — o GitHub Pages publica os arquivos como estão.

## Colocar no ar (mesmo caminho dos outros sites)

1. Pagar o registro do domínio no Registro.br (pedido 32834546).
2. GitHub, conta `mercadoapplebrasil`: criar o repositório `folhinhadobrasil`, subir estes
   arquivos e ligar o GitHub Pages no ramo principal, com o domínio `folhinhadobrasil.com.br`.
3. Cloudflare: adicionar o domínio e criar os registros, todos em "Somente DNS":
   - A `@` → 185.199.108.153
   - A `@` → 185.199.109.153
   - A `@` → 185.199.110.153
   - A `@` → 185.199.111.153
   - CNAME `www` → `mercadoapplebrasil.github.io`
4. Registro.br: trocar os servidores DNS do domínio pelos dois que o Cloudflare indicar.
5. Esperar a propagação, conferir o domínio no GitHub Pages e marcar "Enforce HTTPS".

## Onde ficam os dados

Tudo o que muda fica em listas no `<script>` do `index.html`; os gráficos, o placar e os
números saem sozinhos delas:

- `EV` — as datas.
- `LOG` — "O que mudou".
- `CONG` — "No Congresso agora".
- `PROM` e `PROMD` — as 34 promessas e a data da situação.
- `USD` — dólar (PTAX de venda do Banco Central, série 1 do SGS).
- `IBOV` — fechamento do Ibovespa.
- `SELIC` e `IPCA12` — juros e inflação em 12 meses (séries 432 e 13522 do SGS).

Os blocos "Números de agora" e "Quem vai estar no governo" são texto no HTML.

## O que só aparece no domínio

O botão "Compartilhar no WhatsApp" fica escondido fora de `folhinhadobrasil.com.br`.

## Atualização automática

A tarefa agendada "Atualizar Folhinha do Brasil" (dias úteis, por volta das 6h, 13h e 19h)
edita o `index.html` deste repositório direto e publica. Desde 10/12/2026 o repositório é a fonte
do site; a página antiga no artefato do Claude não é mais usada e o `tools/espelhar.py` fica só como histórico.

Fontes: só oficiais (regra do Vila, 10/12/2026): Planalto e gov.br, Agência Brasil, Diário Oficial,
Câmara, Senado, Congresso, STF, TSE, Banco Central (API do SGS), IBGE e B3. Notícia que só saiu na
imprensa não entra; ministro só entra como "Anunciado" com anúncio oficial do Planalto.
Os nomes que a página já trazia antes da regra continuam marcados como "Escolhido" ou "Cotado" (nunca como
anunciados) até o Planalto confirmar ou descartar; nome novo que só saiu na imprensa não entra nessas listas.

Fim de semana: a tarefa só roda em dia útil. Evento oficial marcado para sábado ou domingo entra na rodada
das 6h de segunda, ou numa rodada extra pedida na hora (rodar a tarefa manualmente).

Notificação: o `.github/workflows/avisar.yml` avisa das 8h às 22h. Rodada publicada antes das 8h fica
esperando e o aviso sai às 8h.

## Padrão dos sites (09/12/2026)

`tools/aplicar-padrao.py` mantém no `index.html` o que todos os sites do Vila têm: ícones completos, tema claro por padrão com a cor da barra do navegador por tema, link de pular para o conteúdo, `<main>`, JSON-LD, contraste do verde e link de Privacidade.
O `tools/espelhar.py` chama esse script depois de copiar a página, então o padrão volta sozinho mesmo que a página do artefato seja regravada. As mesmas trocas (`python3 tools/aplicar-padrao.py --json`) valem na página original.

## Dólar agora (10/12/2026)
O card "Dólar" de "Números de agora" (`id="dolarAgora"`) busca sozinho a PTAX do Banco Central (API oficial Olinda) a cada 5 minutos e mostra o último boletim do dia (10h, 11h, 12h e fechamento às 13h). O valor escrito no HTML é só o reserva, se a API falhar. Não apagar o bloco `<!--dolar-agora-->` do fim da página.

## Faixa "Agora" no topo (10/12/2026)
Faixa em duas linhas logo abaixo da paisagem do cabeçalho (em cima, dólar e euro ao vivo lado a lado; embaixo, o texto rolando) (bloco `<!--faixa-->` no fim da página). Monta sozinha a partir do dólar ao vivo, de "Números de agora", das 4 últimas de "O que mudou" e dos próximos 7 dias. Não precisa editar: atualizar essas seções já atualiza a faixa. Tem botão de pausa e fica parada para quem pede menos movimento.

## Dólar comercial ao vivo (10/12/2026)
Bloco `id="dolarVivo"` no topo de "Números de agora", no estilo do app Bolsa: cotação de mercado da AwesomeAPI (não oficial, pedido do Vila), atualiza a cada 20 s, com gráfico do dia, máxima, mínima e fechamento anterior. A faixa do topo usa esse valor. O card PTAX ao lado continua como a referência oficial do Banco Central. Código no bloco `<!--dolar-vivo-->`.

## Cenário em 4 (11/12/2026)
A paisagem do topo tem tudo em quatro, pelo quarto mandato: 4 raios de sol, 4 araras-azuis, 4 nuvens, 4 morros e 4 palmeiras. Estilos no bloco `<style id="cena4">`. Não redesenhar nas atualizações.

### Cenário em 4, versão de 12/12/2026 (pedido do Vila)
- Sol: voltou o disco limpo (sem raios em triângulo), agora animado: o disco pulsa de leve, o halo respira e 4 ondas de luz saem dele (`.ondas`, 4 círculos).
- Araras: saíram do SVG e ficam na camada `<!--voo-->` (`div.voo`, 4 `span.av`) dentro do `header.sky`. Cruzam o topo de ponta a ponta, da esquerda para a direita, por cima do texto, cada uma com altura, tamanho e velocidade próprios. Não recebem toque (`pointer-events:none`). Com "reduzir movimento" ligado ficam paradas no céu.

### Menu com as cores da bandeira (12/12/2026, pedido do Vila)
- Bloco `<style id="menu-bandeira">` do `index.html` (fora do `tools/menu.html`, que é igual em todos os sites): fita de 4 cores embaixo do nome e uma faixa por item do menu, na ordem verde, amarelo, azul e branco; o item tocado ganha o fundo da cor dele.

### Ficha dos Eleitos (12/12/2026)
- Página nova em `/fichas/` (ver `FICHAS.md`): em pausa desde 28/12/2026, sem data de abertura e não abre sozinha. Prévia em `/fichas/?previa=1`. Dados em `fichas/dados.json`, sempre conferidos com `python3 tools/fichas_valida.py` antes de publicar.
- A rotina da Folhinha não mexe em `fichas/`.

## Linha "Situação em ..." (14/12/2026)

As duas linhas "Situação em ..." (Quem vai estar no governo e Números de agora) ficam dentro de `<span class="sit-em">`. O script `<!--sit-em-->` no fim do `index.html` troca o texto por "Conferido em <data>, às <hora>", lendo o rodapé ("Datas conferidas em ..."), que a rotina atualiza em toda conferência. Não precisa mexer nessa linha à mão.

## Robô dos números (15/12/2026)

`tools/numeros.mjs`, rodado por `.github/workflows/numeros.yml` de segunda a sexta (9h10, 13h40 e 18h40 de Brasília), acrescenta às listas `USD`, `SELIC`, `IPCA12` e `IBOV` do `index.html` o que falta, direto da API do Banco Central (SGS 1, 432, 13522 e 7). Não usa IA, não abre conversa no Claude e nunca apaga nem reescreve valores. O Ibovespa só entra se a série 7 do BC bater com os dias que já estão no site; se não bater, fica para a tarefa "Atualizar Folhinha do Brasil", que desde essa data roda uma vez por dia.

## Lua cheia (29/12/2026, pedido do Vila)

`/lua-cheia/` tem o calendário para assinar (`lua-cheia/lua-cheia.ics`), ligado só no menu. No dia de lua cheia, o bloco `<!--lua-hoje-->` do `index.html` aparece sozinho com o que acontece no Brasil. Tudo sai de `tools/lua.py`; a rotina diária não mexe nisso. Fontes oficiais: USNO (fases) e NASA (eclipses), porque o Observatório Nacional e o INMET ainda não publicavam 2027. No fim de 2027, acrescentar 2028.

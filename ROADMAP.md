# Roadmap · Folhinha do Brasil · folhinhadobrasil.com.br

Contagem de dias até as próximas datas do governo, do Congresso e da economia, com o placar das promessas de campanha. A página é espelho do artefato "Folhinha do Brasil" no Claude (README.md). Padrões dos sites: PADRAO.md no repositório Bolaoloteca.

Atualizado em 09/12/2026.

## Feito
- [x] Notificações (10/12): sino no topo; nova linha em "O que mudou" vira notificação sozinha (ação "Notificar novidades", 8h às 22h)
- [x] Contagem para as próximas datas, com a folhinha da data mais próxima e a linha do tempo
- [x] Novidades, placar das promessas de campanha, andamento no Congresso e quem vai estar no governo
- [x] Dólar, bolsa, Selic e inflação desde a eleição de 2026
- [x] Atualização automática 3 vezes ao dia (6h, 13h e 19h), com publicação direta
- [x] Modo claro como padrão e escuro por botão; botão de atualizar
- [x] Padrão dos sites (09/12): ícones completos (ico, svg, png e Tela de Início), manifest, link de pular para o conteúdo, cor da barra do navegador por tema, 404, Privacidade, robots e sitemap
- [x] Acessibilidade conferida (axe) nos dois modos de cor, em celular e computador, sem violação
- [x] Search Console verificado pelo arquivo HTML e sitemap processado (09/12)
- [x] HTTPS obrigatório ligado no GitHub Pages (09/12)
- [x] Identidade visual (09/12): símbolo novo (a folhinha com o sol nascendo atrás do morro) no topo do site e em todos os ícones; logo, guia em PDF e arquivos no Drive › DESENVOLVEDOR › SITES › Folhinha do Brasil
- [x] Rodapé menor (09/12): duas linhas, letra 13px, mesmo aviso de independência
- [x] **Versão 1.0 (10/12/2026): lançamento público.** O número da versão fica no rodapé; mudança grande daqui pra frente vira 1.1, 1.2…

## Próximos (em ordem)
- [ ] Conferir, nas próximas atualizações automáticas, que o padrão continua no ar (o espelhar.py devolve sozinho)
- [ ] Hospedar as fontes no próprio site (hoje vêm do Google Fonts): mais rápido e sem enviar o IP do visitante ao Google

## Depois
- [ ] Medição de acessos sem cookies
- [ ] Aviso por notificação perto de uma data importante
- [ ] Páginas por assunto (Congresso, economia) para a busca do Google

## Checklist de toda mudança
- git pull --rebase antes de editar e antes de publicar (a tarefa agendada também grava aqui).
- index.html é espelho da página no Claude: mudar na página original e espelhar. Mudança só no repositório se perde na próxima atualização.
- 404.html e privacidade/index.html saem de `python3 tools/paginas.py`; mudar o texto lá.
- Conferir em tela de celular, nos dois modos de cor, e sem erro no console.
- Marcar aqui o que foi feito.

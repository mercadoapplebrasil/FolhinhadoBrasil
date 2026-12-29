# Folhinha do Brasil (folhinhadobrasil.com.br)

Datas, promessas e números do governo. Site estático no GitHub Pages, branch `main`, pasta raiz. Detalhes: `README.md` e `ROADMAP.md`.

## Aqui
- Só fonte oficial (Planalto, gov.br, Diário Oficial, Câmara, Senado, STF, TSE, Banco Central, IBGE, B3). A única exceção é o dólar comercial ao vivo.
- Os dados são as listas `EV`, `LOG`, `CONG`, `PROM`, `USD`, `IBOV`, `SELIC` e `IPCA12` no `<script>` do `index.html`. As quatro últimas são do robô `numeros.yml`.
- `fichas/` está em pausa, sem data. Não abrir nem atualizar sem pedido.
- `lua-cheia/` sai de `tools/lua.py`; `404.html` e `privacidade/`, de `tools/paginas.py`.
- Mudança no `index.html` pode disparar notificação (`avisar.yml` compara o `LOG`): não mexer no `LOG` sem novidade.
- Tom neutro, o mesmo tratamento para todos, sem opinião.

## Regras de todos os sites
- Textos em português do Brasil. Na tela, escreva "notificação", nunca "aviso".
- `git pull --rebase` antes de editar e antes do push: há robôs e tarefas publicando nos repositórios. Nada de comando destrutivo no git.
- Só entra informação com fonte. Nada de segredo, senha ou dado de cliente aqui: o repositório é público.
- Mudou visual ou código: abrir em 375 e 414 px, no claro e no escuro, sem rolagem lateral, sem erro de JavaScript e sem imagem quebrada. Depois do push, conferir se o GitHub Pages publicou.
- Não apagar `CNAME`, `google5dd4744fd3b29297.html` (Search Console) nem os ícones da raiz.
- Padrão completo: `.github/PADRAO-SITES.md` no repositório lotoavenida e `PADRAO.md` no Bolaoloteca (é de lá, em `fonte/`, que sai o `extras.js` de todos).

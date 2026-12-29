# Ficha dos Eleitos (folhinhadobrasil.com.br/fichas)

Monitor da situação na Justiça de senadores, deputados federais, ministros do governo e ministros do STF a partir de 2027.
Projeto do Lucas de 12/12/2026 (PDF "Projeto Ficha dos Eleitos", no Drive em Claude › Sites). O nome é provisório.
**EM PAUSA desde 28/12/2026, por decisão do Lucas, sem data de abertura.** Motivo: os sites oficiais (STF, TSE, STJ, MPF, Senado, Câmara) bloqueiam a rede da tarefa automática, que foi pausada. Para retomar: achar outro jeito de consultar as fontes, religar a tarefa e pôr uma data em `ABRE` no `fichas/index.html`.

## O que já existe (12/12/2026)

- `fichas/index.html`: a página inteira (início com contadores, "o que mudou", agenda, busca, filtros por casa, situação, partido e estado, ficha individual em `#/ficha/<id>`, Metodologia e Como corrigir). Tema claro e escuro, botão de atualizar, feita primeiro para celular.
- Trava: enquanto `ABRE` for `Infinity`, a página mostra só "Projeto em pausa". Ela não abre sozinha.
- Prévia para revisão: `folhinhadobrasil.com.br/fichas/?previa=1` abre a versão completa naquele aparelho (fica guardado; `?previa=0` desfaz).
- `fichas/dados.json`: os dados. Hoje está vazio de propósito: nenhuma pessoa entra antes de conferida.
- `tools/fichas_valida.py`: conferência obrigatória antes de publicar dados. Recusa degrau fora da lista, processo sem link de fonte oficial (`.jus.br`, `.mp.br`, `.leg.br`, `.gov.br`), situação que não bate com o processo mais grave, id repetido e data inválida.
- A página está com `noindex` e fora do `sitemap.xml` e do menu da Folhinha até a abertura.

## Regras que não mudam

- O mesmo critério para todos os partidos. Nenhum texto com opinião, adjetivo ou ironia.
- Degraus fixos: Nada encontrado, Investigado, Denunciado, Réu, Condenado, cabe recurso, Condenado definitivo, Encerrado. Investigado nunca aparece como réu; réu nunca aparece como culpado.
- Só criminal, improbidade e eleitoral. Nada de família, vida pessoal ou processo em segredo de justiça além do que o tribunal tornou público.
- Só entra com número de processo ou documento oficial. Imprensa é pista, não fonte.
- Pedido de terceiro (regra aprovada pelo Lucas em 14/12/2026): só vira processo na ficha o que tem investigação formal (inquérito, denúncia ou ação penal com a pessoa como investigada ou ré). Petição de terceiro (Pet no STF) não vira degrau: entra no campo `pedidos` (`arquivados`, `em_analise` com número e fonte, `fonte` da consulta) e a página mostra em linha neutra. Processo em que a pessoa é vítima, autora ou autoridade impetrada (HC, MS, Rcl, AS, AImp, AO, EI) fica de fora.
- Em 27/12/2026 a consulta do STF foi feita pelo navegador do Lucas para os 18 ministros (7 publicados, 11 com pendência anotada no andamento). Consultar SEMPRE as duas listas (`processosEmTramitacao=sim` e `=nao`) e ir devagar: o site recusa leituras em volume.
- Consulta do STF: da rede da tarefa agendada está bloqueada; funciona pelo navegador do computador do Lucas (API pública digital.stf.jus.br/integracoes-processos/api/public/partes/processos e abas de portal.stf.jus.br/processos).
- Homônimo: nome completo, cargo e o próprio processo têm de bater. Na dúvida, não publica.
- "Nada encontrado" também é afirmação: só vale depois de consultar as fontes (certidões do TSE para eleitos, consulta do STF pelo nome).
- Toda mudança em `dados.json` passa pelo `fichas_valida.py` e vira um commit com o que mudou e a fonte.

## Formato do `dados.json`

`conferido` (data e hora), `cobertura` (por casa: "completo" ou "em andamento"), `mudou` e `agenda` (listas com `data`, `texto`, `id` da pessoa e `fonte`), e `pessoas`:
`id`, `nome`, `nome_completo`, `cargo`, `casa` (STF, Ministros, Senado ou Câmara), `uf`, `partido`, `situacao`, `conferido`, `aviso` (opcional, por exemplo tribunal sem consulta aberta) e `processos`
(`tribunal`, `classe`, `numero`, `area` = Criminal, Improbidade ou Eleitoral, `degrau`, `assunto`, `inicio`, `andamento`, `data_andamento`, `fonte`, `historico` com `data`, `de`, `para`).

## Calendário até a abertura

Plano parado: as datas abaixo são do plano antigo e não valem mais. Não tirar o `noindex` nem pôr no menu.

- [x] 12/12: página, trava de data, prévia, validador e este plano.
- [ ] até 15/12, fase 1 (piloto): os ministros do STF e os ministros do governo já anunciados, na prévia, para o Lucas revisar o formato.
- [ ] 16 a 20/12, fase 2: os 81 senadores.
- [ ] 21 a 29/12, fase 3: os 513 deputados, estado por estado; estado que faltar fica com "em andamento" na cobertura.
- [ ] 30/12, fase 4: rotina de atualização (semanal completa, leve nos dias úteis) e notificação quando alguém mudar de degrau (aviso.json da Folhinha, tipo novo).
- [ ] 31/12 e 01/01, fase 5: revisão final.
- [ ] Na véspera da abertura: tirar o `noindex`, pôr `/fichas/` no `sitemap.xml`, pôr "Fichas" no menu da Folhinha e o link na seção do STF, conferir contadores.

## Decisões do Lucas que faltam

- Nome final (Ficha dos Eleitos, Placar da Justiça ou De Olho na Ficha).
- Canal do "Como corrigir" (um e-mail próprio para isso). Enquanto não houver, a página diz que o canal abre junto com o site. Fica na constante `CONTATO` do `fichas/index.html`.
- Revisão jurídica do texto da metodologia e da página de correções antes de abrir.
- Rotina semanal de atualização depois da abertura (só é criada quando ele pedir).

## Tarefa automática do levantamento

- "Fichas: levantamento" (criada em 12/12/2026, a pedido do Lucas): **PAUSADA em 28/12/2026.** Rodava todo dia às 3h17 de Brasília até 01/01/2027, na ordem STF e ministros, senadores, deputados. Só mexe em `fichas/dados.json`, `fichas/andamento.json` (o caderno dela) e nas caixinhas do calendário acima. Quem ela não conseguir conferir em fonte oficial fica de fora, anotado no andamento.

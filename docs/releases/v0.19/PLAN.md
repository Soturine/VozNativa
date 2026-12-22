# Plano congelado da v0.19 (L2)

Este plano foi fixado antes da primeira medida no sexto conjunto de conferência e antes de qualquer correção. O commit deste plano é o **código congelado**. Uma worktree nesse commit mede o estado de partida com o mesmo script que mede o código novo (`scripts/experiments/v019_conference.py`).

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento (já lidos) | `fire-trial`, `news`, `literary`, `science` (2024), `news-fresh`, `science-2023`, `news-third`, `science-2022`, `news-fourth`, `science-2021`, `news-fifth`, `science-2020` |
| Conferência (nunca lidos) | `news-sixth` e `science-2019`, escolhidos por regra em `2309eba`, antes de qualquer texto ser baixado |

O conjunto de conferência é um holdout novo que a própria equipe escolheu. Não é o holdout independente que a 1.0 exige.

## Mudanças

Todas as mudanças são desenvolvidas só nos corpora de desenvolvimento, e cada uma começa por um teste vermelho.

**L3, diagnóstico (concordância de plural).** Os casos vêm dos falsos alarmes lidos na conferência da v0.18. As regras usam grafia, posição ou classe fechada; nenhuma usa lista de substantivos ou de verbos.

- **Clítico antes de verbo em -em.** Um "os"/"as" que não vem depois de preposição, diante de palavra em -em, é o pronome. Isso vale para o presente do subjuntivo dos verbos em -ar e para o presente dos verbos em -er/-ir ("as doses, as utilizem", "ele os recebem").
  - Ficam fora as palavras em -gem, os substantivos em -em que o diagnóstico já lista ("homem", "ordem", "jovem"), as palavras com sufixo nominal e as palavras de menos de cinco letras.
- **Modificador de composto inglês.** A palavra seguinte, sem pontuação no meio, termina em consoante diferente de "n" seguida de "s", um plural que nenhuma palavra portuguesa tem ("as big techs", "os fast foods").
  - Isso estende a regra da v0.17, que já vale para k, w, y e "th" ("dos serial killers").
  - Um plural com vogal antes do "s" não entra ("os home offices" continua sinalizado).
- **Advérbio de tempo.** A classe fechada dos advérbios de tempo entra na lista de palavras que não são substantivo ("Esses agora", "todos hoje"): agora, hoje, ontem, amanhã, outrora, nunca, jamais, cedo, enfim.
  - "tarde" e "logo" ficam fora, porque também são substantivos ("as tarde", "os logo").
- **"todos" como objeto.** "todos"/"todas" logo depois de "a" ou "para" são o pronome objeto ("a todos trouxe", "para todas basta").
  - Perda aceita: "a todos aluno", sem artigo, deixa de ser apontado.
- **Escrita inclusiva e a preposição "sob".**
  - Um "os"/"as" colado por barra à palavra anterior é desinência inclusiva, não artigo ("estagiárias/os sob").
  - "sob" entra entre as preposições que não são substantivo.

**L4, repetição.** Uma série de três ou mais ocorrências seguidas da mesma palavra ("teste teste teste", "ha ha ha") é deliberada, não deslize, e deixa de ser sinalizada. A palavra dobrada ("leu leu") continua sendo erro formal.

O roteador, o catálogo de padrões e o planner não mudam.

## Critérios no desenvolvimento

- **Erros injetados:** nenhum tipo cai em nenhum dos doze corpora de desenvolvimento.
- **Sinais em texto publicado:**
  - os deslizes reais lidos da v0.13 à v0.18 continuam sinalizados;
  - os falsos alarmes visados somem: "as utilizem", "as big", "Esses agora", "todos trouxe", "os sob" e "teste teste" (quatro vezes);
  - leio e reporto todo sinal que sumir além desses.
- **Planner nas discussões científicas:** sem mudança esperada; reporto qualquer diferença.
- **Suíte e R9:** a suíte completa passa, e a campanha offline (R9) roda nos doze corpora sem linha perdida.

## Conferência (L5): uma vez, código congelado contra o novo

A conferência roda depois de L3 e L4 fechados e commitados, e nada é ajustado depois dela. Uma correção feita com base na conferência transforma o conjunto em desenvolvimento, e a mudança fica registrada como não conferida.

1. **Erros injetados** (semente 18): contagem por tipo, código novo contra congelado. Aceita se nenhum tipo cair.
2. **Sinais em texto publicado:** leio cada sinal dos dois códigos e classifico como deslize real ou falso alarme. Aceita se o código novo não perder nenhum deslize real que o congelado pega e se os falsos alarmes não aumentarem.
3. **Gênero:** sem mudança esperada; reporto as contagens dos dois códigos.
4. **Planner em `science-2019`:** sem mudança esperada. Se as frases editadas sem pedido mudarem, leio as diferenças com a rubrica do F3 da v0.15.
5. **Repetição:** leio cada sinal de palavra repetida que o código novo deixa de dar. Aceita se nenhum for deslize real.
6. **Campanha offline (R9)** nos dois corpora novos, com o código novo: nenhuma linha perdida.

Uma mudança que falhar no seu critério é revertida antes do merge, ou fica registrada como limite, com os dados.

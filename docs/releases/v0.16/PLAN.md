# Plano congelado da v0.16 (G2)

Fixado antes da primeira medida no terceiro conjunto de conferência e antes de qualquer correção. O commit deste plano é o **código congelado**: uma worktree nesse commit mede o estado de partida com o mesmo script (`scripts/experiments/v016_conference.py`).

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento (já lidos) | `fire-trial`, `news`, `literary`, `science` (2024), `news-fresh`, `science-2023` |
| Conferência (nunca lidos) | `news-third` e `science-2022`, escolhidos por regra em `d6241d6` antes de qualquer texto ser baixado |

O conjunto de conferência é um holdout novo escolhido pela própria equipe, não o holdout independente da 1.0.

## Mudanças

Todas são desenvolvidas só nos corpora de desenvolvimento, com teste vermelho antes da correção. Nenhuma lista de substantivos ou de verbos: classe de palavra, grafia ou pista de gênero.

**G3, diagnóstico (concordância de plural e palavra repetida):**
- preposição depois de determinante plural não é substantivo ("diversos sobre", "os até");
- grafia que não existe em palavra portuguesa nativa (k, w, y, "th") não é substantivo português ("as fake news", "dos think tanks", "aos advocacy");
- plural latino ("os loci") não é singular português;
- uma palavra com inicial maiúscula no meio da frase, seguida da mesma em minúscula, é símbolo ou nome ("Al/Na na");
- recall: palavra terminada em ditongo átono (-ia, -ie, -io, -ua...) com acento escrito antes é nome ("as família", "as prévia"), não o imperfeito (-ia de "fazia" não leva acento).

**G4, gênero:** a citação acadêmica com espaços dentro dos parênteses (`( Debert, 1999 )`) e a citação narrativa (`Silva (2019)`, `Silva et al. (2019)`) contam como pista acadêmica.

**G5, planner:**
- uma abreviação de chat escrita toda em maiúsculas é sigla ("TB" de tuberculose);
- um estrangeirismo dentro de fórmula ("log(x)", "log 10") ou de nome em inglês com iniciais maiúsculas não é sugestão de troca.

## Critérios no desenvolvimento

- Erros injetados: nenhum tipo cai em nenhum corpus de desenvolvimento.
- Sinais em texto publicado: os deslizes reais lidos na v0.13 e na v0.15 continuam sinalizados; os falsos alarmes visados somem.
- Gênero: o número de textos inferidos como `academic` sobe nas discussões científicas; em `literary` e `fire-trial` não aparece nenhum `academic` novo; em `news` e `news-fresh`, no máximo 2 novos em cada.
- Suíte completa e campanha offline (R9) nos seis corpora sem linha perdida.

## Conferência (G6): uma vez, código congelado contra o novo

Roda depois de G3–G5 fechados e commitados. Nenhum ajuste depois dela: uma correção feita com base na conferência faz o conjunto virar desenvolvimento, e a mudança fica registrada como não conferida.

1. **Erros injetados** (semente 18): por tipo, contagem do novo contra o congelado. Aceita se nenhum tipo cair.
2. **Sinais em texto publicado:** leio cada sinal dos dois códigos e classifico como deslize real ou falso alarme. Aceita se o novo não perder nenhum deslize real que o congelado pega e se os falsos alarmes não aumentarem.
3. **Gênero:** textos `academic` em `science-2022` (novo contra congelado) e textos `academic` em `news-third` (no máximo 2 novos).
4. **Planner** em `science-2022`: leio as frases que cada código editaria sem pedido, com a rubrica do F3 da v0.15 (`justified`, `debatable`, `unjustified`, `meaning_risk`). Aceita se a fração `unjustified` + `meaning_risk` do novo for menor que a do congelado. Também reporto quantas frases `justified` deixaram de ser propostas. A leitura é feita por modelo, não por pessoa: é descritiva e não sustenta afirmação de qualidade.
5. **Campanha offline (R9)** nos dois corpora novos, com o código novo: nenhuma linha perdida.

Uma mudança que falhar no seu critério é revertida antes do merge ou fica registrada como limite, com os dados.

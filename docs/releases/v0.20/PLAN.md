# Plano congelado da v0.20 (M2)

Este plano foi fixado antes da primeira medida no sétimo conjunto de conferência e antes de qualquer correção. O commit deste plano é o **código congelado**: uma worktree nesse commit mede o estado de partida com o mesmo script (`scripts/experiments/v020_conference.py`) que mede o código novo.

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento (já lidos) | `fire-trial`, `news`, `literary`, `science` (2024), `news-fresh`, `science-2023`, `news-third`, `science-2022`, `news-fourth`, `science-2021`, `news-fifth`, `science-2020`, `news-sixth`, `science-2019` |
| Conferência (nunca lidos) | `news-seventh` e `science-2018`, escolhidos por regra em `476c853`, antes de qualquer texto ser baixado |

O conjunto de conferência é um holdout novo, escolhido pela própria equipe. Não é o holdout independente da 1.0.

## Mudança

A mudança é desenvolvida só nos corpora de desenvolvimento, com teste vermelho antes da correção.

**M3, diagnóstico (concordância de plural): pronome antes de particípio.** No tempo composto com o sujeito posposto ao auxiliar, o determinante-pronome fica entre o auxiliar e o particípio ("tendo alguns assinalado", "haviam todos votado"). Nesse caso "alguns" é o sujeito, e a palavra seguinte é o particípio, não um substantivo singular.

A regra se apoia em posição e classe fechada:
- a palavra anterior é uma forma de "ter" ou de "haver", de uma lista fechada de formas;
- o determinante é um dos que já podem ser pronome (`todos`, `alguns`, `muitos`, `outros`...);
- a palavra seguinte tem terminação de particípio masculino singular (-ado, -ido, -ito, -eito, -osto, -erto).

Ficam fora:
- terminação de particípio sem o auxiliar antes ("alguns resultado" continua sinalizado). Muitos substantivos terminam em -ado ou -ido ("estado", "mercado", "partido");
- "os"/"as" depois do auxiliar ("tendo os assinalado"), porque o clítico já tem regra própria.

Perda aceita: um erro real depois do auxiliar ("tendo alguns estado ..." no lugar de "alguns estados") deixa de ser apontado.

O roteador, o catálogo de padrões e o planner não mudam.

## Critérios no desenvolvimento

- **Erros injetados:** nenhum tipo cai em nenhum dos catorze corpora de desenvolvimento.
- **Sinais em texto publicado:** o falso alarme visado ("alguns assinalado") some. Leio e reporto todo outro sinal que sumir. Os deslizes reais lidos da v0.13 à v0.19 continuam sinalizados.
- **Planner:** sem mudança esperada; reporto qualquer diferença.
- **Suíte e R9:** a suíte completa passa, e a campanha offline (R9) não perde linha em nenhum dos catorze corpora.

## Conferência (M4): uma vez, código congelado contra o novo

Roda depois de M3 fechado e commitado. Nenhum ajuste depois dela: uma correção feita com base na conferência faz o conjunto virar desenvolvimento, e a mudança fica registrada como não conferida.

1. **Erros injetados** (semente 18): contagem por tipo, código novo contra congelado. Aceita se nenhum tipo cair.
2. **Sinais em texto publicado:** leio cada sinal dos dois códigos e classifico como deslize real ou falso alarme. Aceita se o novo não perder nenhum deslize real que o congelado pega e se os falsos alarmes não aumentarem.
3. **Gênero:** sem mudança esperada; reporto as contagens dos dois códigos.
4. **Planner em `science-2018`:** sem mudança esperada. Se as frases mudarem, leio as diferenças com a rubrica do F3 da v0.15.
5. **Padrão novo:** reporto se o sétimo conjunto tem o padrão. Se não tiver, a regra fica registrada como conferida só no desenvolvimento.
6. **Campanha offline (R9)** nos dois corpora novos, com o código novo: nenhuma linha perdida.

Uma mudança que falhar no seu critério é revertida antes do merge ou fica registrada como limite, com os dados.

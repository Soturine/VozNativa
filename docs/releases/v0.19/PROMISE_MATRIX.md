# Matriz de promessas — o que a v0.19 mudou

A matriz completa continua em [`../v0.14/PROMISE_MATRIX.md`](../v0.14/PROMISE_MATRIX.md), com os deltas da [v0.15](../v0.15/PROMISE_MATRIX.md), da [v0.16](../v0.16/PROMISE_MATRIX.md), da [v0.17](../v0.17/PROMISE_MATRIX.md) e da [v0.18](../v0.18/PROMISE_MATRIX.md). Toda linha que não aparece aqui mantém o estado de lá. Nenhuma linha foi apagada.

## Gates da 1.0

| Gate | v0.18 | v0.19 | Evidência | O que falta |
|---|---|---|---|---|
| 1 fidelidade | PARTIAL | PARTIAL | a campanha offline não perde nenhuma linha em catorze corpora, dois deles nunca lidos ([AUDIT](AUDIT.md#l5--conferência-única-código-congelado-78cb2eb-contra-o-novo-d93c0d8)) | revisão humana cega; holdout independente |
| 4 falsos positivos | PARTIAL | PARTIAL | desenvolvimento: os nove falsos alarmes visados somem, mais sete do mesmo padrão, e nenhum deslize real se perde; conferência: os falsos alarmes caem de 3 para 1, sem nenhum deslize real perdido | holdout independente; padrão novo registrado (pronome antes de particípio) |
| 6 regressões bloqueiam | PASS (CI #142) | PASS na CI final da v0.19 | erros injetados idênticos por tipo em catorze corpora | — |

## Fila e itens herdados

| ID | Promessa | v0.18 | v0.19 | Implementação / evidência / commit |
|---|---|---|---|---|
| L05, L06, L09 | ortografia, gramática, diagnóstico | PARTIAL | PARTIAL | L3 e L4 (`361d32b`) cobrem: o clítico antes de -em; o composto inglês; o advérbio de tempo; "a todos" como objeto; a barra inclusiva e "sob"; a série de três ou mais repetições |
| L10, L11 | NO_CHANGE, orçamento de correções | MEASURED_SMALL | MEASURED_SMALL | sem mudança no planner; uma edição ruim ("a todos trouxe") deixa de ser proposta no desenvolvimento |
| I-07 | corpus real ampliado | PARTIAL | PARTIAL | sexto conjunto escolhido por regra mecânica, com manifestos em `evals/v019/` |
| I-14 | estável 1.0 | BLOCKED | BLOCKED | faltam a revisão humana cega e o holdout independente, que dependem de pessoas |

## Pendências da v0.18 resolvidas ou medidas

| Pendência | v0.19 |
|---|---|
| clítico depois de vírgula, antes do subjuntivo ("as doses, as utilizem") | corrigido; conferido só no desenvolvimento |
| termo inglês sem k, w ou y nas duas palavras ("as big techs") | corrigido; conferido ("das big techs" sai) |
| advérbio de tempo depois de determinante ("Esses agora") | corrigido; conferido ("Muitos agora" sai) |
| pronome objeto depois de determinante ("a todos trouxe") | corrigido; conferido só no desenvolvimento |
| escrita inclusiva com barra ("as/os") | corrigido, com "sob" entre as preposições; conferido só no desenvolvimento |
| repetição dentro de citação literal ("teste teste teste") | corrigido pela série de três ou mais; conferido só no desenvolvimento |

## Novas pendências registradas

| Pendência | Origem | Condição para mexer |
|---|---|---|
| pronome antes de particípio ("tendo alguns assinalado") | L5 | um conjunto novo em que conferir |

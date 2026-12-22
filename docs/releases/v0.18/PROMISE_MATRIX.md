# Matriz de promessas — o que a v0.18 mudou

A matriz completa continua em [`../v0.14/PROMISE_MATRIX.md`](../v0.14/PROMISE_MATRIX.md), com os deltas da [v0.15](../v0.15/PROMISE_MATRIX.md), da [v0.16](../v0.16/PROMISE_MATRIX.md) e da [v0.17](../v0.17/PROMISE_MATRIX.md). Toda linha que não aparece aqui mantém o estado de lá. Nenhuma linha foi apagada.

## Gates da 1.0

| Gate | v0.17 | v0.18 | Evidência | O que falta |
|---|---|---|---|---|
| 1 fidelidade | PARTIAL | PARTIAL | campanha offline sem linha perdida em doze corpora, dois deles nunca lidos ([AUDIT](AUDIT.md#k5--conferência-única-código-congelado-207e6c7-contra-o-novo-7e404c6)) | revisão humana cega; holdout independente |
| 4 falsos positivos | PARTIAL | PARTIAL | desenvolvimento: seis dos sete falsos alarmes da v0.17 somem, nenhum deslize real perdido; conferência: um falso alarme a menos, nenhum deslize real perdido; o planner propõe menos edições ruins (28,7% → 22,4%) | holdout independente; padrões novos registrados (clítico depois de vírgula, inglês sem k/w/y nas duas palavras, advérbio de tempo, escrita inclusiva, repetição citada) |
| 6 regressões bloqueiam | PASS (CI #141) | PASS na CI final da v0.18 | a medida de desenvolvimento barrou a regra do composto sem hífen, que escondia erros injetados | — |

## Fila e itens herdados

| ID | Promessa | v0.17 | v0.18 | Implementação / evidência / commit |
|---|---|---|---|---|
| L05, L06, L09 | ortografia, gramática, diagnóstico | PARTIAL | PARTIAL | K3 (`aa9555c`, `c55482e`): sigla em maiúsculas igual a determinante, advérbio em -mente e de lugar; composto sem hífen revertido; acerto recuperado: "as semente" |
| L10, L11 | NO_CHANGE, orçamento de correções | MEASURED_SMALL | MEASURED_SMALL | K4 (`1fca42a`): tríade só com palavra avaliativa; edições ruins não pedidas caem nos três corpora rotulados do desenvolvimento e 28,7% → 22,4% na conferência; uma `justified` perdida no desenvolvimento (`sci-0048`), nenhuma na conferência |
| I-07 | corpus real ampliado | PARTIAL | PARTIAL | quinto conjunto por regra mecânica, manifestos em `evals/v018/` |
| I-14 | estável 1.0 | BLOCKED | BLOCKED | faltam revisão humana cega e holdout independente, que dependem de pessoas |

## Pendências da v0.17 resolvidas ou medidas

| Pendência | v0.18 |
|---|---|
| sigla toda em maiúsculas igual a um determinante ("SUAS alterou") | corrigida (K3); conferida só no desenvolvimento, porque o quinto conjunto não tem o padrão |
| advérbio depois de determinante ("dos aproximadamente", "todos acima") | corrigido por terminação e por classe fechada (K3); na conferência sai "esses acima"; "Esses agora" (advérbio de tempo) continua |
| termo composto sem hífen ("os conta próprias") | tentado e revertido: a grafia não dá o gênero e a regra escondia erros injetados; continua limite |
| tríade sobre lista real em texto científico | resolvida (K4): o sufixo abstrato não conta sozinho |

## Novas pendências registradas

| Pendência | Origem | Condição para mexer |
|---|---|---|
| clítico depois de vírgula antes do subjuntivo ("as doses, as utilizem") | K5 | um conjunto novo em que conferir |
| termo inglês sem k, w ou y nas duas palavras ("as big techs") | K5 | idem |
| advérbio de tempo e pronome objeto depois de determinante ("Esses agora", "a todos trouxe") | K5 | idem, por classe de palavra |
| escrita inclusiva com barra ("as/os professores/as") | K5 | idem |
| repetição dentro de citação literal ("teste teste teste") | K5 | idem |
| metadiscurso vazio sozinho não basta ao planner (`sci-0048`) | K4 | é a regra P3; mexer nela muda todas as pistas fracas |

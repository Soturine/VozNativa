# Matriz de promessas — o que a v0.17 mudou

A matriz completa continua em [`../v0.14/PROMISE_MATRIX.md`](../v0.14/PROMISE_MATRIX.md), com os deltas da [v0.15](../v0.15/PROMISE_MATRIX.md) e da [v0.16](../v0.16/PROMISE_MATRIX.md). Toda linha que não aparece aqui mantém o estado de lá. Nenhuma linha foi apagada.

## Gates da 1.0

| Gate | v0.16 | v0.17 | Evidência | O que falta |
|---|---|---|---|---|
| 1 fidelidade | PARTIAL | PARTIAL | campanha offline sem linha perdida em dez corpora, dois deles nunca lidos ([AUDIT](AUDIT.md#k5--conferência-única-código-congelado-96c14d7-contra-o-novo-c22c96e)) | revisão humana cega; holdout independente |
| 4 falsos positivos | PARTIAL | PARTIAL | desenvolvimento: sete falsos alarmes da v0.16 somem, nenhum deslize real perdido; conferência: sinais idênticos; o planner propõe menos edições ruins (34,4% → 23,2%) | holdout independente; padrões novos registrados (sigla em maiúsculas igual a possessivo, advérbio depois de determinante, tríade sobre lista real) |
| 6 regressões bloqueiam | PASS (CI #140) | PASS na CI final da v0.17 | a suíte e a medida de desenvolvimento barraram a primeira versão da regra de coordenação (vírgula) | — |

## Fila e itens herdados

| ID | Promessa | v0.16 | v0.17 | Implementação / evidência / commit |
|---|---|---|---|---|
| L05, L06, L09 | ortografia, gramática, diagnóstico | PARTIAL | PARTIAL | K3 (`f076467`): sigla com caixa mista, termo estrangeiro composto, imperfeito em -ía, clítico coordenado; acerto perdido aceito: "as baía" |
| L10, L11 | NO_CHANGE, orçamento de correções | MEASURED_SMALL | MEASURED_SMALL | K4 (`7e58c7b`): edições ruins não pedidas 31,3% → 21,8% e 33,7% → 23,0% no desenvolvimento, 34,4% → 23,2% na conferência; nenhuma `justified` perdida |
| I-07 | corpus real ampliado | PARTIAL | PARTIAL | quarto conjunto por regra mecânica, manifestos em `evals/v017/` |
| I-14 | estável 1.0 | BLOCKED | BLOCKED | faltam revisão humana cega e holdout independente, que dependem de pessoas |

## Pendências da v0.16 resolvidas ou medidas

| Pendência | v0.17 |
|---|---|
| sigla com caixa mista ("as eSF") | corrigida (K3); conferida só no desenvolvimento, porque o quarto conjunto não tem o padrão |
| inglês sem k, w ou y ("dos serial killers") | corrigido quando a palavra seguinte tem grafia estrangeira (K3); "os home office" continua fora |
| clítico + verbo ("os instruía", "os oprime e os explora") | corrigido pelo imperfeito em -ía e pela coordenação (K3); fora disso continua precisando de léxico ("e as reúne") |
| cadeia nominal em texto científico sem citação | resolvida sem depender do gênero (K4): composto "N de N" e termo repetido |

## Novas pendências registradas

| Pendência | Origem | Condição para mexer |
|---|---|---|
| sigla toda em maiúsculas igual a um determinante ("SUAS alterou") | K5 | um conjunto novo em que conferir |
| advérbio depois de determinante ("dos aproximadamente", "todos acima") | K5 | idem, por classe de palavra |
| termo composto sem hífen ("os conta próprias") | K5 | idem |
| tríade sobre lista real em texto científico | K5 | é o motivo do planner que mais erra agora |

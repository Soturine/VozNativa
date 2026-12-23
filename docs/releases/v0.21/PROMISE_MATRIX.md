# Matriz de promessas: o que a v0.21 mudou

A matriz completa continua em [`../v0.14/PROMISE_MATRIX.md`](../v0.14/PROMISE_MATRIX.md), com os deltas da [v0.15](../v0.15/PROMISE_MATRIX.md) à [v0.20](../v0.20/PROMISE_MATRIX.md). Os IDs são os originais. Toda linha que não aparece aqui mantém o estado de lá, e nenhuma linha foi apagada.

## Gates da 1.0

| Gate | v0.20 | v0.21 | Evidência | O que falta |
|---|---|---|---|---|
| 1 fidelidade | PARTIAL | PARTIAL | R9 sem linha perdida em dezoito corpora e no estrato histórico ([AUDIT](AUDIT.md#n4-conferência-única-código-congelado-67f47f7-contra-o-novo-344fcbb)) | revisão humana cega; holdout independente |
| 4 falsos positivos | PARTIAL | PARTIAL | desenvolvimento: o falso alarme visado some, sem erro injetado perdido; conferência: sinais idênticos ao congelado (5 reais, 3 falsos) | holdout independente; dois padrões novos registrados |
| 6 regressões bloqueiam | PASS (CI #144) | PASS na CI final da v0.21 | erros injetados idênticos por tipo em dezoito corpora e no estrato histórico | — |

## Fila e itens herdados

| ID | Promessa | v0.20 | v0.21 | Implementação / evidência / commit |
|---|---|---|---|---|
| L05, L06, L09 | ortografia, gramática, diagnóstico | PARTIAL | PARTIAL | N3 `344fcbb`: clítico antes de -ifica/-iza (conferido só no desenvolvimento) |
| L10, L11 | NO_CHANGE, orçamento de correções | MEASURED_SMALL | MEASURED_SMALL | uma edição ruim do planner ("as qualifica") deixa de ser proposta |
| L17–L19 | corpus, ingestão, splits | PARTIAL | PARTIAL | oitavo conjunto por regra commitada antes do download, com manifestos em `evals/v021/` |
| I-14 | estável 1.0 | BLOCKED | BLOCKED | faltam revisão humana cega e holdout independente |

## Pendências da v0.20 resolvidas ou medidas

| Pendência | v0.21 |
|---|---|
| clítico antes de verbo em -a ("as qualifica") | corrigido pelo sufixo verbal (-ifica, -iza); o oitavo conjunto não tem o caso |

## Novas pendências registradas

| Pendência | Origem | Condição para mexer |
|---|---|---|
| crase antes de adjetivo em -ar ("à regular participação"), com correção automática | N4 | um sinal que separe adjetivo de infinitivo; no mínimo, rebaixar a ação de correção automática para sugestão quando a palavra pode ser adjetivo |
| clítico depois de "e" antes de verbo em -a ("e os coloca", "e as transforma") | N4 (herdado "e as reúne") | um sinal que não seja só a terminação |

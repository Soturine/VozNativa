# Matriz de promessas: o que a v0.23 mudou

A matriz completa continua em [`../v0.14/PROMISE_MATRIX.md`](../v0.14/PROMISE_MATRIX.md), com os deltas da [v0.15](../v0.15/PROMISE_MATRIX.md) à [v0.22](../v0.22/PROMISE_MATRIX.md). Os IDs são os originais. Toda linha que não aparece aqui mantém o estado de lá, e nenhuma linha foi apagada.

## Gates da 1.0

| Gate | v0.22 | v0.23 | Evidência | O que falta |
|---|---|---|---|---|
| 1 fidelidade | PARTIAL | PARTIAL | placar, escala e medida colados por "x" protegidos (`dc501b0`), com confirmação em texto novo; R9 sem linha perdida ([AUDIT](AUDIT.md)) | revisão humana cega; holdout independente |
| 4 falsos positivos | PARTIAL | PARTIAL | desenvolvimento: quatro falsos alarmes a menos; conferência: de 4 para 2 em 303 textos, com os mesmos 11 deslizes reais; um dos 2 tem correção automática ("à escolar") | holdout independente |
| 6 regressões bloqueiam | PASS (CI #147) | PASS na CI final da v0.23 | erros injetados idênticos por tipo nos 23 corpora de desenvolvimento e nos quatro de conferência | — |

## Fila e itens herdados

| ID | Promessa | v0.22 | v0.23 | Implementação / evidência / commit |
|---|---|---|---|---|
| L05, L06, L09 | ortografia, gramática, diagnóstico | PARTIAL | PARTIAL | T3 e T5 `dc501b0`, confirmados em texto novo |
| L07, L21 | semântica, proteção de dados | PARTIAL | PARTIAL | T4 `dc501b0`, confirmado em texto novo |
| L10, L11 | NO_CHANGE, orçamento de correções | MEASURED_SMALL | MEASURED_SMALL | uma correção automática que apagava metade de um nome científico deixa de ser aplicada |
| L17–L19 | corpus, ingestão, splits | PARTIAL | PARTIAL | décimo conjunto por regra commitada antes do download, com dois estratos dirigidos aos casos |
| I-14 | estável 1.0 | BLOCKED | BLOCKED | faltam revisão humana cega e holdout independente |

## Pendências da v0.22 resolvidas ou medidas

| Pendência | v0.23 |
|---|---|
| nome científico depois de parêntese, com correção automática | corrigida e confirmada em texto novo |
| placar ("1x0") não protegido | corrigida e confirmada em texto novo |
| clítico antes de subjuntivo de desejo ("Deus os abençoe") | corrigida para nomes divinos e confirmada em texto novo |

## Novas pendências registradas

| Pendência | Origem | Condição para mexer |
|---|---|---|
| "relacionadas à escolar": a correção automática tira uma crase certa, com o substantivo subentendido | T6 | cumpre o critério de entrada; conferir em conjunto novo |
| "as fdp": sigla em minúsculas | T6 | três ou mais casos |
| "Ações como estas mantém": erro real com explicação errada | T6 | separar pronome sujeito de determinante antes de verbo |

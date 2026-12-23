# Matriz de promessas: o que a v0.22 mudou

A matriz completa continua em [`../v0.14/PROMISE_MATRIX.md`](../v0.14/PROMISE_MATRIX.md), com os deltas da [v0.15](../v0.15/PROMISE_MATRIX.md) à [v0.21](../v0.21/PROMISE_MATRIX.md). Os IDs são os originais. Toda linha que não aparece aqui mantém o estado de lá, e nenhuma linha foi apagada.

## Gates da 1.0

| Gate | v0.21 | v0.22 | Evidência | O que falta |
|---|---|---|---|---|
| 1 fidelidade | PARTIAL | PARTIAL | hora "14h30min" protegida (`728dc55`); R9 sem linha perdida em relação ao congelado no nono conjunto; "1x0" ainda não é protegido | revisão humana cega; holdout independente |
| 3 regionalidade | PARTIAL | PARTIAL | 109 registros de 1889 em 19 estados ([AUDIT](AUDIT.md#a3-e-a4-vocabulário-regional-de-1889-ebb4994)) | fonte licenciada entre 1889 e 1994; revisão humana |
| 4 falsos positivos | PARTIAL | PARTIAL | desenvolvimento: dez falsos alarmes a menos, nenhum erro injetado perdido; conferência: sinais idênticos ao congelado (4 reais, 2 falsos) | holdout independente |
| 5 proveniência e licença | ACCEPTED_RISK (Q05) | ACCEPTED_RISK (Q05) | sem mudança no risco aceito; termos lidos de cada fonte nova, e nenhuma fonte sem licença entrou ([AUDIT](AUDIT.md#s1-fontes-históricas)) | a primeira estável limpa passa a ser a Latest |
| 6 regressões bloqueiam | PASS (CI #146) | PASS na CI final da v0.22 | erros injetados idênticos por tipo nos dezenove corpora de desenvolvimento | — |

## Fila e itens herdados

| ID | Promessa | v0.21 | v0.22 | Implementação / evidência / commit |
|---|---|---|---|---|
| L04 | TaskContext aberto, gênero explícito | TESTED_LOCAL | TESTED_LOCAL | gênero `discurso-de-plenario` `1c5b552`; sem gênero informado, 93 de 100 discursos ficam sem gênero |
| L05, L06, L09 | ortografia, gramática, diagnóstico | PARTIAL | PARTIAL | P3 e P4 `f3477d0`; conferidos só no desenvolvimento, porque o nono conjunto não tem os casos |
| L07, L21 | semântica, proteção de dados | PARTIAL | PARTIAL | hora "14h30min" `728dc55` (não conferida em fala nova) |
| L10, L11 | NO_CHANGE, orçamento de correções | MEASURED_SMALL | MEASURED_SMALL | uma correção automática que estragava texto certo ("à regular") deixa de ser proposta |
| L12–L15 | atlas, dialeto, história, oralidade | TESTED_LOCAL (atlas, período); história NOT_RUN | TESTED_LOCAL (atlas, período, 1889); oralidade PARTIAL | A3 e A4 `ebb4994`; O1 mede só fala formal transcrita |
| L17–L19 | corpus, ingestão, splits | PARTIAL | PARTIAL | nono conjunto e estrato de fala por regra commitada antes do download, com manifestos em `evals/v022/` |
| L20 | Voice Profile | TESTED_LOCAL (capacidade) | TESTED_LOCAL (capacidade) | sem mudança; a qualidade depende da revisão humana cega |
| L30 | pesquisa e licenças | PASS | PASS | HistLing, LHisPB, PHPB, PHPB Hub e Tycho Brahe lidos na página oficial; nenhum entrou no produto |
| I-14 | estável 1.0 | BLOCKED | BLOCKED | faltam revisão humana cega e holdout independente |

## Pendências da v0.21 resolvidas ou medidas

| Pendência | v0.22 |
|---|---|
| crase antes de adjetivo em -ar, com correção automática | corrigida pelo substantivo feminino que vem depois; nome próprio também |
| clítico depois de "e" antes de verbo em -a | corrigido quando vem depois uma preposição de lugar ou de destino |
| atlas histórico (A3 da v0.20) | um dicionário de 1889, em domínio público, conferido em duas digitalizações |

## Novas pendências registradas

| Pendência | Origem | Condição para mexer |
|---|---|---|
| clítico antes de subjuntivo de desejo ("Deus os abençoe") | O1 | um sinal que não seja só a terminação em -e; hoje é só sugestão |
| tratamento misturado com dois destinatários | O1 | um sinal de mudança de destinatário |
| regionalidade entre 1889 e 1994, conversa espontânea, comunidades digitais | A3, O1, C1 | fonte datada com licença |
| nome científico repetido depois de parêntese ("(Coturnix coturnix)"), com correção automática | P5 | primeira a resolver: reconhecer o parêntese como meio de frase |
| placar ("1x0") não protegido | P5 (R9) | separar placar de dimensão e de sinal de vezes |

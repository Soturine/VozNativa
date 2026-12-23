# Matriz de promessas: o que a v0.20 mudou

A matriz completa continua em [`../v0.14/PROMISE_MATRIX.md`](../v0.14/PROMISE_MATRIX.md), com os deltas da [v0.15](../v0.15/PROMISE_MATRIX.md), da [v0.16](../v0.16/PROMISE_MATRIX.md), da [v0.17](../v0.17/PROMISE_MATRIX.md), da [v0.18](../v0.18/PROMISE_MATRIX.md) e da [v0.19](../v0.19/PROMISE_MATRIX.md). Os IDs são os originais. Toda linha que não aparece aqui mantém o estado de lá, e nenhuma linha foi apagada.

Estados usados: PASS, PARTIAL, MEASURED_SMALL, TESTED_LOCAL, BLOCKED, NOT_RUN, NOT_ADOPTED, ACCEPTED_RISK, N/A.

## Gates da 1.0

| Gate | v0.19 | v0.20 | Evidência | O que falta |
|---|---|---|---|---|
| 1 fidelidade | PARTIAL | PARTIAL | R9 sem linha perdida em dezesseis corpora e no estrato histórico ([AUDIT](AUDIT.md#m1m4-o-sétimo-conjunto-e-a-conferência)) | revisão humana cega; holdout independente |
| 3 regionalidade | PARTIAL | PARTIAL | período no `in_text`; inquérito do interior (ALiB QSL 85); a Skill ao vivo abstém em 1850 e cita fonte, escala e idade da amostra para hoje ([AUDIT](AUDIT.md#q1-teste-ao-vivo-da-skill)) | revisão por falantes; evidência histórica datada; DF |
| 4 falsos positivos | PARTIAL | PARTIAL | conferência: sinais idênticos ao congelado (7 reais, 2 falsos); desenvolvimento: 5 falsos alarmes visados somem, mais 2 do mesmo padrão, sem erro injetado perdido | holdout independente |
| 5 proveniência/licença | ACCEPTED_RISK (Q05) | ACCEPTED_RISK (Q05) | sem mudança; fontes novas com licença lida na fonte (CC BY 4.0, domínio público) | a primeira estável limpa vira a Latest |
| 6 regressões bloqueiam | PASS (CI #143) | PASS na CI final da v0.20 | erros injetados idênticos por tipo em dezesseis corpora; suíte completa | — |
| 8 skill-only × system-level | MEASURED_SMALL | MEASURED_SMALL | Q1: 13 sessões, com e sem Skill | campanha maior, juiz cego, outros hosts |

## Linhas do mandato de consolidação

| ID | Promessa | v0.19 | v0.20 | Implementação / evidência / commit |
|---|---|---|---|---|
| L04 | TaskContext aberto, gênero explícito | PARTIAL | TESTED_LOCAL | G1 `407744a`: o gênero do catálogo pedido leva a família ao diagnóstico, ao planner e ao motor; medida em 787 textos |
| L05, L06, L09 | ortografia, gramática, diagnóstico | PARTIAL | PARTIAL | M3 `79a66f8` (conferido só no desenvolvimento); C1 `8990785`; composto com hífen `e265ad3` (não conferido) |
| L08 | literatura | PARTIAL | PARTIAL | edições literárias planejadas com gênero explícito: 85 → 0; custo: 8 correções automáticas viram licença literária |
| L10, L11 | NO_CHANGE, orçamento | MEASURED_SMALL | MEASURED_SMALL | edições acadêmicas com gênero explícito: 133 → 75; nenhum plano passa de sem mudança a edição |
| L12–L15 | atlas, dialeto, história, oralidade | TESTED_LOCAL (atlas, épocas) | TESTED_LOCAL (atlas, período); história NOT_RUN | A1 `4e5e879` + `51ee2b8`; A2 `4e5e879`; A3 sem fonte datada |
| L16 | Knowledge Watcher | PASS | PASS | sem mudança |
| L17–L19 | corpus, ingestão, splits | PARTIAL | PARTIAL | sétimo conjunto e estrato histórico por regra commitada antes do download, com manifestos (`evals/v020/`), dedup contra os conjuntos anteriores e licença por item |
| L27, L28 | baselines, juízo humano | PARTIAL | PARTIAL | baseline sem Skill no Q1; juízo humano BLOCKED (pessoas) |
| L30 | pesquisa e licenças | PASS | PASS | Alfa/ALiB lido no PDF; o TLS falho do site do ALiB não foi contornado |
| L31 | Observatory/Studio | TESTED_LOCAL | TESTED_LOCAL | sem mudança |
| L32 | dogfood recíproco | DONE | DONE (leitura) | issues e PRs abertos de Assertiva, Derivanta e Derivanta-Engine lidos em 22/12: nenhum pede algo à VozNativa; nada modificado lá |
| L34 | segurança, privacidade | PASS | PASS | texto de corpus fora do checkout; fixtures inventadas; User-Agent genérico; privacy gate antes do push |
| VO-04 | Skill e qualidade editorial | MEASURED_SMALL | MEASURED_SMALL | Q1 ([AUDIT](AUDIT.md#q1-teste-ao-vivo-da-skill)) |
| E06 | identidade e ativação | PARTIAL | PARTIAL | Skill disparou em 10/10 sessões com Skill; Codex e Gemini NOT_RUN |
| V011-GAP-34 | condensação | BLOCKED (medição) | BLOCKED (medição) | B4 |
| I-14 | estável 1.0 | BLOCKED | BLOCKED | faltam revisão humana cega e holdout independente |

## Pendências da v0.19 resolvidas ou medidas

| Pendência | v0.20 |
|---|---|
| pronome antes de particípio ("tendo alguns assinalado") | corrigido; o sétimo conjunto não tem o padrão, então ficou conferido só no desenvolvimento |

## Novas pendências registradas

| Pendência | Origem | Condição para mexer |
|---|---|---|
| clítico antes de verbo em -a ("as qualifica") | M4 | um sinal que não seja só a terminação |
| evidência regional datada antes de 1994 | A3 | fonte verificável com licença |
| estrato histórico com cartas | C1 | outra fonte de cartas datadas de autor brasileiro |

# v0.28: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v028-cross-paragraphs`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.27](../v0.27/EXECUTION_STATE.md#encerramento-24122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, no máximo duas tentativas. Aberta em 24/12/2026 sob a autorização do mantenedor para as versões seguintes ("vai fazendo todas as versoes proximas de forma autonoma, sem me perguntar, dando merge e tals") |
| Base | `main` `88fbb6b` (tag `v0.27.0rc1` em `5156135`; depois dela, só o registro do encerramento) |
| Branch | `evolution/v028-cross-paragraphs` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; tag `v0.28.0rc1` e pre-release; publicar a página; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Critério de entrada

O da v0.22: três ou mais falsos alarmes, correção automática que estraga texto certo ou furo de fidelidade.

| Padrão | Decisão |
|---|---|
| citação que atravessa parágrafos: nenhuma das 100 já lidas é protegida | entra (T3): furo de fidelidade; a regra da v0.27 foi reprovada |
| um sinal solto entre espaços; frase colada sem a aspa que fecha | não entram: um caso cada |
| trecho estrangeiro no meio de uma frase em português, sem aspas | não entra: nenhum dano em texto publicado |

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | décimo quinto conjunto, por regra antes de qualquer texto | DONE | `scripts/v028_build_conference_corpora.py` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3 | P0 | citação entre parágrafos, com reconhecimento da aspa esquecida | REPROVADA | duas tentativas, `c7824ea` e `734c95e`; retirada em `1cb0731` ([AUDIT](AUDIT.md)) |
| T4 | P0 | leitura das passagens e conferência: código congelado contra o novo, uma vez | DONE | `cross-news`, `cross-voices`, `news-seventeenth` e `cross-source`; `source-random` fica sem leitura |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| E1 | P0 | qualificação final, CI manual e merge; sem tag, porque o código é o da `0.27.0rc1` | DONE | ver "Encerramento" |

## Encerramento (24/12/2026)

Trabalho encerrado e integrado, **sem versão nova**: a mudança da rodada foi reprovada e o produto é o da `0.27.0rc1`.

| Item | Estado |
|---|---|
| Merge | PR #33 → `main` `aa1d504`; a diferença para a cabeça conferida pela CI manual #154 (8/8, `dd6e67b`) está só em caminhos de evidência |
| Tag e release | nenhuma; a pre-release mais nova continua `v0.27.0rc1` e a Latest, `v0.10.0` |
| Página | sem mudança |
| Branches e PRs | branch da rodada apagada (remota e local); as duas worktrees removidas; nenhum PR aberto |
| Conjuntos | `cross-news`, `cross-voices`, `cross-source` e `news-seventeenth` passam a ser desenvolvimento; `source-random` continua sem leitura e pode servir à próxima conferência |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas e separam a candidata da 1.0. O pacote está pronto em [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md).
2. **PROOFREAD dentro da citação que atravessa parágrafos:** uma palavra dobrada nela é corrigida em 75 de 79 casos no Wikisource e em 58 de 82 na Global Voices. Primeiro item da próxima rodada, só na correção automática: ali um erro de leitura custa uma sugestão a mais, e não uma proteção errada.
3. **`compare` na mesma citação:** a mudança dentro dela não é apontada como mudança de citação. O que falta é o livro em que só alguns parágrafos reabrem as aspas (8 das 16 perdidas).
4. **Dois tracinhos (`″`) no lugar da aspa** e a aspa de abrir no fim da frase: comuns na Global Voices, lidos errado ou não lidos.
5. **Os itens 3 a 6** da [v0.27](../v0.27/EXECUTION_STATE.md#encerramento-24122026), sem mudança.

## Log

- 24/12/2026: T0. Rodada aberta a partir de `main` `88fbb6b`.
- 24/12/2026: T3, primeira tentativa em `c7824ea`. Um ajuste registrado no [PLAN_2](PLAN_2.md) antes de qualquer conjunto novo.
- 24/12/2026: T4. `cross-news` (66 notícias, 84 passagens lidas) conferido uma vez: a primeira tentativa é reprovada nos critérios 2 e 3. O conjunto passa a ser desenvolvimento; os outros continuam sem leitura. Segunda e última tentativa em [PLAN_3](PLAN_3.md).
- 24/12/2026: T3, segunda tentativa em `734c95e`. Nos 49 conjuntos já lidos: 74 das 86 citações de forma clara protegidas inteiras; das 80 junções, uma errada (`lit-0118`); nenhuma aspa esquecida registrada é juntada; na forma duvidosa, 62 de 65 citações saem iguais do PROOFREAD com uma palavra dobrada. R9 sem linha perdida em `cross-quotes`, `cross-xn`, `literary` e `cross-news`. Suíte: 2.042 passam, 3 pulados.
- 24/12/2026: T4, segunda tentativa. `cross-voices` (100 textos, 118 passagens lidas, 27 que não são citação) cumpre os sete critérios: palavra apagada apontada em 78 de 82; 2 das 27 juntadas; 86 junções, 2 erradas (97,7%); nenhum alerta ao unir parágrafos entre as 81 protegidas; nenhuma citação protegida alterada pelo PROOFREAD. `news-seventeenth` (120 notícias, 5 passagens) não tem citação entre parágrafos, e nada muda nela. Faltam `cross-source` e `source-random`.
- 24/12/2026: T4. `cross-source` (100 textos, 101 passagens lidas, 14 que não são citação) reprova a segunda tentativa no critério 1: palavra apagada apontada em 63 de 79 (79,7%; o mínimo é 80%). A regra sai em `1cb0731`, sem ajuste e sem terceira tentativa.
- 24/12/2026: CI manual #154 em `dd6e67b`, 8/8. Suíte local: 2.028 passam, 3 pulados. Merge `aa1d504` (PR #33); branch e worktrees removidas; seção "Encerramento" registrada.

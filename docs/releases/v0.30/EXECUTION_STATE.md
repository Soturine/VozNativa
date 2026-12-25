# v0.30: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v030-published-doubles`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.29](../v0.29/EXECUTION_STATE.md#encerramento-25122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, no máximo duas tentativas. Aberta em 25/12/2026 sob a autorização do mantenedor para as versões seguintes ("vai fazendo todas as versoes proximas de forma autonoma, sem me perguntar, dando merge e tals") |
| Base | `main` `f6071c3`; em `voznativa/`, o código da `0.29.0rc1` |
| Branch | `evolution/v030-published-doubles` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; tag `v0.30.0rc1` e pre-release; publicar a página; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Critério de entrada

O da v0.22: três ou mais falsos alarmes, correção automática que estraga texto certo ou furo de fidelidade.

| Padrão | Decisão |
|---|---|
| palavra repetida que é do texto, apagada pelo PROOFREAD | entra (T3): cerca de um quinto de 1.230 correções em texto publicado |
| trecho estrangeiro no meio de uma frase em português | não entra: era o primeiro item herdado, mas só aparece com erro injetado; nenhum dano em 5.650 textos publicados |
| `compare` na citação que atravessa parágrafos | não entra: reprovado duas vezes na v0.28 |

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | repetições publicadas, por regra antes de abrir a metade de conferência | DONE | `scripts/experiments/v030_doubled.py` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3 | P0 | repetição intencional não é corrigida sozinha | REPROVADA | uma tentativa, `63ed208`; retirada em `2b31fa4` ([AUDIT](AUDIT.md)) |
| T4 | P0 | leitura das correções e conferência: código congelado contra o novo, uma vez | DONE | 1.184 correções lidas em `f7a704e`; critérios 1 e 3 reprovados; critério 5 NOT_RUN |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| E1 | P0 | qualificação final, CI manual e merge; sem tag, porque o código é o da `0.29.0rc1` | DONE | ver "Encerramento" |

## Encerramento (25/12/2026)

Trabalho encerrado e integrado, **sem versão nova**: a mudança da rodada foi reprovada e o produto é o da `0.29.0rc1`.

| Item | Estado |
|---|---|
| Merge | PR #35 → `main` `e485658`; a diferença para a cabeça conferida pela CI manual #156 (8/8, `a92cca1`) está só em caminhos de evidência |
| Tag e release | nenhuma; a pre-release mais nova continua `v0.29.0rc1` e a Latest, `v0.10.0` |
| Página | sem mudança |
| Branches e PRs | branch da rodada apagada (remota e local); as duas worktrees removidas; nenhum PR aberto |
| Conjuntos | as duas metades dos dumps passam a ser desenvolvimento: 2.414 correções com resposta conhecida |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas e separam a candidata da 1.0. O pacote está pronto em [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md).
2. **Palavra repetida que é do texto, apagada pelo PROOFREAD:** 393 das 1.184 correções em texto publicado. Primeiro item da próxima rodada, agora com as correções mantidas também lidas antes de fixar a regra, e com fontes novas na conferência.
3. **Trecho estrangeiro no meio de uma frase em português, sem aspas:** só aparece com erro injetado.
4. **`compare` na citação que atravessa parágrafos:** reprovado duas vezes na v0.28.
5. **As demais** do "Encerramento" da [v0.29](../v0.29/EXECUTION_STATE.md#encerramento-25122026), sem mudança.

## Log

- 25/12/2026: T0. Rodada aberta a partir de `main` `f6071c3`. O alvo herdado foi trocado depois de ler as 57 correções automáticas que o código publicado faz em 5.650 textos já lidos: nenhuma era de trecho estrangeiro, e três apagavam repetição correta.
- 25/12/2026: T1. Metade de desenvolvimento: 78.202 páginas, 1.230 correções. Metade de conferência: 77.306 páginas, 1.184 correções.
- 25/12/2026: T3 em `63ed208`: 332 das 1.230 correções retiradas no desenvolvimento, todas de repetição intencional. Suíte: 2.041 passam, 3 pulados.
- 25/12/2026: T4. As 1.184 correções da conferência lidas e registradas em `f7a704e`: 393 são do texto. O código novo poupa 295 (75,1%; o mínimo era 90%), e 98 das 874 correções que ainda faz estragam texto certo (11,2%; o máximo era 2%). A regra sai em `2b31fa4`, sem ajuste.
- 25/12/2026: releitura das correções mantidas no desenvolvimento: a estimativa de 1,3% de dano estava errada (ver [AUDIT](AUDIT.md)).
- 25/12/2026: CI manual #156 em `a92cca1`, 8/8. Suíte local: 2.038 passam, 3 pulados.
- 25/12/2026: merge `e485658` (PR #35); branch e worktrees removidas; seção "Encerramento" registrada.

# v0.47: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.47`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.46](../v0.46/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 26/12/2026: abrir a versão seguinte sem perguntar |
| Alvo | `compare`: corte pedido pela pessoa contado como falha, e valor citado dado como inexistente (N5) |
| Base | `2337756`, registro da v0.46 sobre a `main` `2b87f72`; produto `0.45.0rc1` |
| Branch | `evolution/v0.47` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees da v0.46 e desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N5 | P1 | corte pedido não vira falha por causa de um valor novo; valor citado não é "novo" | DONE (passou na segunda tentativa) | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-c467763-passou) |
| N6 | P2 | falhas de causa, negação e modo em texto encurtado: separar as falsas | READY (próxima rodada) | [v0.46](../v0.46/PLAN.md) |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (próxima rodada, se for defeito em uso real) | [v0.45](../v0.45/PLAN.md) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #171 8/8; PR #49; merge `f9ee086`; tag e pre-release `v0.47.0rc1` |

## Log

- 26/12/2026: rodada aberta sobre o registro da v0.46, `2337756`.
- 26/12/2026: primeira tentativa, `70791f2`: 62 → 37 textos reprovados, mas duas alterações plantadas escaparam (critério 3). Segunda tentativa congelada com os mesmos limites.
- 26/12/2026: segunda tentativa, `c467763`, outras 160 sessões: passou nos seis critérios.
- 26/12/2026: CI manual [#171](https://github.com/Soturine/VozNativa/actions/runs/51948446295) sobre `f4d17eb`: 8 de 8. Suíte local: 2.167 testes, 3 pulados.
- 26/12/2026: PR #49 integrado em `f9ee086`; tag e pre-release `v0.47.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.48 abre em seguida pelo N6.

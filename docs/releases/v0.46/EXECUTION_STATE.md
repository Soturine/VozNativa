# v0.46: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.46`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.45](../v0.45/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 26/12/2026: abrir a versão seguinte sem perguntar |
| Alvo | `compare`: corte pedido pela pessoa contado como falha, e valor citado dado como inexistente (N5) |
| Base | `2b87f72`, `main` depois da v0.45; produto `0.45.0rc1` |
| Branch | `evolution/v0.46` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N5 | P1 | corte pedido não vira falha por causa de um valor novo; valor citado não é "novo" | FAILED duas vezes; código retirado; retomado na v0.47 | [AUDIT.md](AUDIT.md) |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (próxima rodada, se for defeito em uso real) | [v0.45](../v0.45/PLAN.md) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | não se aplica (sem versão) | — |

## Log

- 26/12/2026: rodada aberta sobre `2b87f72`.
- 26/12/2026: primeira tentativa, `f7f4401`: reprovou nos critérios 1 (73 textos reprovados, limite 62) e 3 (uma alteração escapou).
- 26/12/2026: segunda tentativa congelada, com os mesmos limites, antes de medir os 153 textos novos.
- 26/12/2026: segunda tentativa, `ceb72d5`: 44 textos reprovados (limite 43) e 3 só na nova. Código retirado. **Rodada encerrada sem versão.** A v0.47 abre em seguida pelo mesmo defeito.

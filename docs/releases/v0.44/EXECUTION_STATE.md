# v0.44: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.44`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do registro da [v0.43](../v0.43/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 26/12/2026: abrir a versão seguinte sem perguntar |
| Alvo | `compare`: alerta falso quando a edição só corrige um engano |
| Base | `main` `2091cff`, produto `0.43.0rc1` |
| Branch | `evolution/v0.44`; o registro entra na `main` pelo PR da v0.45 |
| Autorizado | o da [v0.43](../v0.43/EXECUTION_STATE.md#identidade-da-rodada) |
| Não autorizado | o da [v0.43](../v0.43/EXECUTION_STATE.md#identidade-da-rodada) |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N3 | P1 | `compare` acusa quem só corrige um engano | REPROVADA (duas tentativas); retirada | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-reprovou-no-critério-5); retomada na v0.45 |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |

## Log

- 26/12/2026: rodada aberta a partir de `main` `2091cff`.
- 26/12/2026: primeira tentativa, `fd16939`: reprovou nos critérios 1 e 5.
- 26/12/2026: segunda tentativa, `94a31d2`: reprovou no critério 5.
- 26/12/2026: regra retirada. **Rodada encerrada sem versão**, sem tag e sem release.

# Rastreabilidade cumulativa (rodada integral)

> Estado **atual** por ID, na candidata `evolution/integral-voznativa-v1`. Linhas sem mudança nesta rodada apontam para a matriz da v0.12 ([`../v0.12/TRACEABILITY.md`](../v0.12/TRACEABILITY.md)), que continua sendo o registro dos estados daquela versão; nenhuma linha antiga é apagada. Estados: PASS, PARTIAL, FAIL, NOT_RUN, BLOCKED, DEFERRED, REJECTED, N/A, OPEN, FIXED.

## Origens (PRs e branches)

| Origem | Disposição | SHA | Evidência |
|---|---|---|---|
| PR #7 0.12.0rc1 | INTEGRATED (base) | `6641330` | [`PLAN.md`](PLAN.md) |
| PR #8 metodologia | INTEGRATED (merge, reconciliação semântica da seção 3) | `7c7f6d7` → `16a1d69` | METHODOLOGY seções 7–8 |
| `docs/adaptive-assurance-research-20261207` | EQUIVALENT (cherry-pick `-x` em `c76c2d6`) | `23e12f3` | diff vazio do arquivo |
| 16 branches históricas | N/A (ancestrais da `main`) | — | `git rev-list --left-right --count` |
| `dev/v0.10.5` local (3 commits) | decidido no CP0 da v0.12; não repetido | `038a2ba`, `0259dab`, `869f0c7` | [`../v0.12/PLAN.md`](../v0.12/PLAN.md) |

## Hipóteses da PR #8

| ID | Estado | Evidência | Próxima ação |
|---|---|---|---|
| VN-A falso bloqueio antes do juiz | OPEN (inventário) | — | fila #4 |
| VN-B seleção lexicográfica | OPEN (reprodução) | — | fila #3 |
| VN-C juiz que inventaria só o fácil | reproduzido (estático) | pares de dev; [`PLAN.md`](PLAN.md) | sonda live e critério |

## Pacotes VN12, VN-E, VN-L/T, VO, gaps herdados

Sem mudança até agora: estados e destinos da matriz da v0.12.

## Gates da 1.0 (ROADMAP)

| Gate | Estado atual | Falta |
|---|---|---|
| 1 fidelidade separada de naturalidade | PARTIAL | holdout independente, revisão humana |
| 2 consistência de voz | NOT_RUN | corpus consentido, avaliação humana |
| 3 regionalidade | NOT_RUN | evidência revisada, falantes |
| 4 falsos positivos | PARTIAL | replay R9 na candidata final |
| 5 proveniência/licença | PARTIAL | Q05 (mantenedor) |
| 6 regressões bloqueiam release | PARTIAL | qualificação e CI final na candidata |
| 7 detector fora do objetivo | PASS (Q09) | reexecutar na candidata |
| 8 skill-only × system-level | PARTIAL (Q03) | nenhum sistema externo executado |
| 9 adapter/modelo especializado | N/A | não adotado |

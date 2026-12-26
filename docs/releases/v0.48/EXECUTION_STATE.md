# v0.48: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.48`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.47](../v0.47/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 26/12/2026: abrir a versão seguinte sem perguntar |
| Alvo | a resposta que a Skill dá à pessoa fala a língua da ferramenta, porque o agente só tinha um JSON em códigos para ler (N7) |
| Base | `8ba1ff1`, registro da v0.47; produto `0.47.0rc1` |
| Branch | `evolution/v0.48` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N6 | P2 | falhas de causa, negação e modo em texto encurtado: separar as falsas | encerrado sem mudança | [PLAN.md](PLAN.md#o-que-foi-tentado-antes-n6) |
| N7 | P1 | a resposta à pessoa cita status, gates e códigos | reprovado duas vezes; volta na v0.49 | [AUDIT.md](AUDIT.md) |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (próxima rodada, se for defeito em uso real) | [v0.45](../v0.45/PLAN.md) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | não se aplica: rodada sem versão | |

## Log

- 26/12/2026: rodada aberta sobre o registro da v0.47, `8ba1ff1`.
- 26/12/2026: a regra do N6 saiu no desenvolvimento, antes de qualquer conferência. O alvo passou a ser o N7.
- 26/12/2026: primeira tentativa, `eaba804`: a resposta melhorou em todos os critérios, mas 5 textos com erro grave contra 1 (limite: 3 a mais). Segunda tentativa congelada com os mesmos limites.
- 26/12/2026: segunda tentativa, `10d778f`: 16 entregas reprovadas contra 12 (limite: 3 a mais). **Rodada encerrada sem versão.** A v0.49 abre em seguida pelo mesmo defeito.

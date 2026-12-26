# v0.50: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.50`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.49](../v0.49/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 26/12/2026: abrir a versão seguinte sem perguntar |
| Alvo | pedidos com pressa, pequenos ou em forma de pergunta não acionam a Skill (N8) |
| Base | `5237283`, registro da v0.49; produto `0.49.0rc1` |
| Branch | `evolution/v0.50` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N8 | P1 | pedidos com pressa, pequenos ou em forma de pergunta não acionam a Skill | DONE (passou na segunda tentativa) | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-500de26-passou) |
| N9 | P2 | algumas respostas comparam e ainda escrevem "não comparei com o original" | READY | [v0.49](../v0.49/AUDIT.md#limites) |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (se for defeito em uso real) | [v0.45](../v0.45/PLAN.md) |
| N10 | P1 | "vai de encontro a" (contraria) virou "vai ao encontro de" (concorda) numa correção, e o `compare` não avisou | READY: primeiro item da v0.51 | uma das 64 sessões inteiras da primeira conferência; reproduzido com frase inventada |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #173 8/8; PR #51; merge `e8137b7`; tag e pre-release `v0.50.0rc1` |

## Log

- 26/12/2026: rodada aberta sobre o registro da v0.49, `5237283`.
- 26/12/2026: primeira conferência em `cdf99c0` reprovou no critério 1; pedidos da segunda registrados em `f7db298`, antes da nova descrição.
- 26/12/2026: segunda tentativa, `500de26`: passou nos cinco critérios. O disco encheu durante a medição; 58 sessões refeitas, por horário.
- 26/12/2026: CI manual [#173](https://github.com/Soturine/VozNativa/actions/runs/52021520364) sobre `e12cf81`: 8 de 8. Suíte local: 2.191 testes, 3 pulados.
- 26/12/2026: PR #51 integrado em `e8137b7`; tag e pre-release `v0.50.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.51 abre em seguida pelo N10.

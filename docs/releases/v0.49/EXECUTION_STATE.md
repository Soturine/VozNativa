# v0.49: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.49`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.48](../v0.48/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 26/12/2026: abrir a versão seguinte sem perguntar |
| Alvo | a resposta que a Skill dá à pessoa fala a língua da ferramenta (N7) |
| Base | `443d874`, registro da v0.48; produto `0.47.0rc1` |
| Branch | `evolution/v0.49` (leva também os commits da v0.48, que não tinha PR) |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N7 | P1 | a resposta à pessoa cita status, gates e códigos | DONE (passou na segunda tentativa) | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-4a1e927-passou) |
| N8 | P1 | "Resume, por favor. Tenho um minuto para ler." e "Revisão rápida aqui…" muitas vezes não acionam a Skill | READY (v0.50) | [AUDIT.md](AUDIT.md#limites) |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (próxima rodada, se for defeito em uso real) | [v0.45](../v0.45/PLAN.md) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #172 8/8; PR #50; merge `25d9c11`; tag e pre-release `v0.49.0rc1` |

## Log

- 26/12/2026: rodada aberta sobre o registro da v0.48, `443d874`.
- 26/12/2026: primeira tentativa, `f2a5143`: passou em tudo, menos no critério 3; duas respostas calaram uma mudança que a página mostrava cortada. Segunda tentativa congelada com os mesmos limites.
- 26/12/2026: segunda tentativa, `4a1e927`, outros 144 textos: passou em todos os critérios.
- 26/12/2026: CI manual [#172](https://github.com/Soturine/VozNativa/actions/runs/51984689785) sobre `4cdbbb0`: 8 de 8. Suíte local: 2.189 testes, 3 pulados.
- 26/12/2026: PR #50 integrado em `25d9c11`; tag e pre-release `v0.49.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.50 abre em seguida pelo N8.

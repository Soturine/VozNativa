# v0.45: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.45`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do registro da [v0.44](../v0.44/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 26/12/2026: abrir a versão seguinte sem perguntar |
| Alvo | `compare`: alerta falso quando a edição só corrige um engano (N3) |
| Base | `ad65237`, registro da v0.44 sobre a `main` `2091cff`; produto `0.43.0rc1` |
| Branch | `evolution/v0.45` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees da v0.44 e desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N3 | P1 | `compare` não acusa quem só corrige um engano | DONE (passou na segunda tentativa) | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-passou) |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (próxima rodada, se for defeito em uso real) | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-passou) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #170 8/8; PR #48; merge `17cb2fc`; tag e pre-release `v0.45.0rc1` |

## Log

- 26/12/2026: rodada aberta sobre o registro da v0.44, `ad65237`.
- 26/12/2026: primeira tentativa, `9f9b5a5`: 137 textos em vez dos 300 previstos; sem amostra para o critério 1.
- 26/12/2026: segunda tentativa, mesmo código, 760 textos científicos (`0d4502a`): passou.
- 26/12/2026: CI manual [#170](https://github.com/Soturine/VozNativa/actions/runs/51938440342) sobre `cc08f84`: 8 de 8. Suíte local: 2.150 testes, 3 pulados.
- 26/12/2026: PR #48 integrado em `17cb2fc`; tag e pre-release `v0.45.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.46 abre em seguida, por um defeito visto em uso real.

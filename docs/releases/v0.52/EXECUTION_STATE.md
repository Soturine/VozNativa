# v0.52: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.52`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.51](../v0.51/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 26/12/2026: abrir a versão seguinte sem perguntar |
| Alvo | resumo que nega o que o original afirma, ou o contrário, sem que o `compare` reprove (N14, N13) |
| Base | `a8c262d`, registro da v0.51; produto `0.51.0rc1` |
| Branch | `evolution/v0.52` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N9 | P2 | algumas respostas comparam e ainda escrevem "não comparei com o original" | READY | [v0.49](../v0.49/AUDIT.md#limites) |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (se for defeito em uso real) | [v0.45](../v0.45/PLAN.md) |
| N12 | P2 | explicação em tópicos sempre reprova: numeração dos itens lida como número, título em maiúsculas como nome | READY (24 de 3.080 textos; só 1 reprova por isso) | 8 de 8 explicações nas conferências da v0.50 |
| N13 | P1 | com corte pedido, "está ligado a" → "não tem relação com" não reprova mais | DONE | [PLAN.md](PLAN.md#resultado-ca93800-passou) |
| N14 | P1 | com corte pedido, um "não" posto ou tirado de uma afirmação passa sem falha | DONE | [PLAN.md](PLAN.md#resultado-ca93800-passou) |
| N15 | P1 | com corte pedido, alegação que vira fato ("segundo a imprensa, teria contratado" → "contratou") | READY | cerca de metade das 27 inversões de certeza que passaram na conferência da v0.51 |
| N16 | P1 | causa inventada pelo resumo só vira pergunta | READY | 35 de 50 na mesma conferência |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #175 8/8; PR #53; merge `50ab309`; tag e pre-release `v0.52.0rc1` |

## Log

- 26/12/2026: rodada aberta sobre o registro da v0.51, `a8c262d`.
- 26/12/2026: conferência de `ca93800`, 320 sessões sobre 160 notícias novas: passou nos seis critérios.
- 26/12/2026: CI manual [#175](https://github.com/Soturine/VozNativa/actions/runs/52046445867) sobre `5214fa8`: 8 de 8. Suíte local: 2.205 testes, 3 pulados.
- 26/12/2026: PR #53 integrado em `50ab309`; tag e pre-release `v0.52.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.53 abre em seguida pelo N15.

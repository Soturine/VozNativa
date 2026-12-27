# v0.51: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.51`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.50](../v0.50/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 26/12/2026: abrir a versão seguinte sem perguntar |
| Alvo | resumo certo reprovado por um "não", um "pode" ou uma causa que saiu com o trecho cortado (N11); palavras parecidas de sentido oposto (N10) |
| Base | `9da2683`, registro da v0.50; produto `0.50.0rc1` |
| Branch | `evolution/v0.51` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N11 | P1 | resumo ou e-mail certo reprovado por negação, modo ou causa que saiu com o trecho cortado | DONE | [PLAN.md](PLAN.md#resultado-e468ad8-passou) |
| N9 | P2 | algumas respostas comparam e ainda escrevem "não comparei com o original" | READY | [v0.49](../v0.49/AUDIT.md#limites) |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (se for defeito em uso real) | [v0.45](../v0.45/PLAN.md) |
| N10 | P1 | "vai de encontro a" virou "vai ao encontro de", e o `compare` não avisou | DONE | [PLAN.md](PLAN.md#resultado-e468ad8-passou) |
| N12 | P2 | explicação em tópicos sempre reprova: numeração dos itens lida como número, título em maiúsculas como nome | READY (24 de 3.080 textos; só 1 reprova por isso) | 8 de 8 explicações nas conferências da v0.50 |
| N13 | P1 | com corte pedido, "está ligado a" → "não tem relação com" não reprova mais | READY | [AUDIT.md](AUDIT.md#limites) |
| N14 | P1 | das 150 mentiras bem escritas da conferência, o `compare` só acusa 51 | READY | [AUDIT.md](AUDIT.md#limites) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #174 8/8; PR #52; merge `c548d21`; tag e pre-release `v0.51.0rc1` |

## Log

- 26/12/2026: rodada aberta sobre o registro da v0.50, `9da2683`.
- 26/12/2026: conferência de `e468ad8`, 320 sessões sobre 160 notícias novas: passou nos sete critérios, dois deles no limite.
- 26/12/2026: CI manual [#174](https://github.com/Soturine/VozNativa/actions/runs/52032119546) sobre `710f0f6`: 8 de 8. Suíte local: 2.199 testes, 3 pulados.
- 26/12/2026: PR #52 integrado em `c548d21`; tag e pre-release `v0.51.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.52 abre em seguida pelo N13 e pelo N14.

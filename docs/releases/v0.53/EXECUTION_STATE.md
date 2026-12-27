# v0.53: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.53`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.52](../v0.52/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 26/12/2026: abrir a versão seguinte sem perguntar |
| Alvo | resumo certo reprovado pelos cortes que a pessoa pediu, só porque traz um nome novo (N17) |
| Base | `7c71115`, registro da v0.52; produto `0.52.0rc1` |
| Branch | `evolution/v0.53` |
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
| N17 | P1 | com corte pedido, um nome novo faz de todo corte uma falha | DONE, na segunda tentativa | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-b21c0f5-passou) |
| N15 | P2 | com corte pedido, alegação que vira fato ("segundo a imprensa, teria contratado" → "contratou") | READY | raro em uso real: 1 caso claro em 1.719 textos entregues |
| N16 | P1 | causa inventada pelo resumo só vira pergunta | READY | 35 de 50 na mesma conferência |
| N19 | P1 | com corte pedido, um "não", "deve" ou "pode" contado a mais ou a menos reprova resumo certo ("o texto não informa…", frase cortada inteira) | READY, próximo alvo | única causa em cerca de 40 dos 121 textos reprovados nas conferências da v0.51 à v0.53 |
| N18 | P2 | placar trocado ("3x1" → "3x2") não é falha com corte pedido | READY | [PLAN.md](PLAN.md#desenvolvimento) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #176 8/8; PR #54; merge `59bda05`; tag e pre-release `v0.53.0rc1` |

## Log

- 27/12/2026: rodada aberta sobre o registro da v0.52, `7c71115`. A fila apontava para o N15; a contagem nos textos entregues mostrou que o N17 acontece muito mais.
- 27/12/2026: conferência de `35476d5`, 320 sessões sobre 160 notícias novas: não passou no critério 3 (3 nomes trocados escapam, limite 2).
- 27/12/2026: conferência de `b21c0f5`, 380 sessões sobre 190 notícias novas: passou nos seis critérios.
- 27/12/2026: CI manual [#176](https://github.com/Soturine/VozNativa/actions/runs/52062239239) sobre `92910dc`: 8 de 8. Suíte local: 2.211 testes, 3 pulados.
- 27/12/2026: PR #54 integrado em `59bda05`; tag e pre-release `v0.53.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.54 abre em seguida pelo N19.

# v0.57: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.57`;
> 3. confirmar que o `git status` está limpo;
> 4. ler "Onde parou" e a "Fila", e retomar o primeiro item em andamento ou `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.56](../v0.56/EXECUTION_STATE.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 27/12/2026: abrir as versões seguintes sem perguntar |
| Alvo | erros de concordância e de "a" que o `diagnose` não via (N23) |
| Base | a v0.56, ainda em conferência quando esta rodada abriu |
| Branch | `evolution/v0.57` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios, publicar qualquer dado dos documentos privados |

## Onde parou (27/12/2026)

As quatro regras passaram na segunda conferência, e a do particípio saiu ([resultado](PLAN.md#segunda-conferência-passou-sem-o-particípio)). **Próximo passo:** a qualificação final (E1). Já estão abertas `evolution/v0.58`, `evolution/v0.59` e `evolution/v0.60`.

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N23 | P1 | "devido as chuvas", "a dois anos atrás", "os mesmo artigos", "existe muitos motivos" | DONE | [PLAN.md](PLAN.md#segunda-conferência-passou-sem-o-particípio) |
| N26 | P2 | "uma vez definida as rotas": o particípio que não concorda | falhou duas vezes (9 de 71, 12 de 83); fora do programa. Só volta com regra nova para "visto os restos terem sido achados" | idem |
| H1b | P1 | pacote da revisão cega com 30 pares ou mais (o atual tem 18) | READY, com a Skill da v0.56 | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| N16 | P1 | causa inventada pelo resumo só vira pergunta | tentado e recusado como falha; continua pergunta | [v0.54](../v0.54/PLAN.md#o-que-foi-medido-e-recusado) |
| N15 | P2 | com corte pedido, alegação que vira fato | READY, raro: 1 caso claro em 1.719 textos | herdado |
| N18 | P2 | placar trocado ("3x1" → "3x2") não é falha com corte pedido | READY, raro: 11 trechos em 1.590 textos | herdado |
| N20 | P2 | com corte pedido, troca entre nomes da própria notícia pode passar como pergunta | READY | 2 de 107 na [v0.53](../v0.53/AUDIT.md#limites) |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (se for defeito em uso real) | [v0.45](../v0.45/PLAN.md) |
| N12 | P2 | explicação em tópicos sempre reprova | a lista numerada foi corrigida na v0.56; o resto continua READY (24 de 3.080 textos) | [v0.56](../v0.56/AUDIT.md) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| H3 | P2 | conversa, DF e vocabulário de 1932 a 1993 | BLOCKED (fonte) | [SOURCES](../v0.54/SOURCES.md) |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #180 8/8; PR #58; merge `c513a96`; tag e pre-release `v0.57.0rc1` |

## Log

- 27/12/2026: rodada aberta durante as conferências da v0.55 e da v0.56.
- 27/12/2026: uma constante de `diagnose.py` estava definida duas vezes, e a primeira não valia; a morta saiu, sem mudar nada.
- 27/12/2026: segunda conferência; a regra do particípio falhou de novo e saiu. As outras passaram nos seis critérios.
- 27/12/2026: v0.56 integrada nesta branch; documentos da versão prontos.
- 27/12/2026: CI manual [#180](https://github.com/Soturine/VozNativa/actions/runs/52110233805) sobre `c2318af`: 8 de 8. Suíte local: 2.299 passaram, 4 puladas, nenhuma falha.
- 27/12/2026: PR #58 integrado em `c513a96`; tag e pre-release `v0.57.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.58 continua em `evolution/v0.58`.

# v0.61: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.61`;
> 3. confirmar que o `git status` está limpo;
> 4. ler "Onde parou" e a "Fila", e retomar o primeiro item em andamento ou `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.60](../v0.60/EXECUTION_STATE.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 27/12/2026: abrir as versões seguintes sem perguntar |
| Alvo | o número que está no lugar de outro (N18) |
| Base | a v0.60, ainda em conferência quando esta rodada abriu |
| Branch | `evolution/v0.61` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios, publicar qualquer dado dos documentos privados |

## Onde parou (27/12/2026)

A conferência passou nos seis critérios ([resultado](PLAN.md#resultado-passou)). A v0.60 fechou sem versão, e o registro dela vem nesta branch. **Próximo passo:** a qualificação final (E1); depois, o pacote novo da revisão cega (H1b) e outra tentativa para os nomes (N20).

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N18 | P1 | número do original no lugar de outro, placar inclusive, passa sem aviso | DONE | [PLAN.md](PLAN.md#resultado-passou) |
| N20 | P1 | troca entre nomes do próprio original passa sem pergunta | falhou duas vezes; READY para outra tentativa, com as quatro causas corrigidas e textos novos | [v0.60](../v0.60/PLAN.md) |
| N27 | P1 | num resumo pedido, a página pergunta pelo que saiu com a frase cortada | DONE | [v0.59](../v0.59/PLAN.md) |
| N24 | P1 | "E. coli", "D. João", "et al. (2016)": a frase seguia e o programa a cortava | DONE | [v0.58](../v0.58/PLAN.md) |
| N4 | P1 | `role_or_order_swapped` acusa troca de lado sem troca | DONE | [v0.58](../v0.58/PLAN.md) |
| N26 | P2 | "uma vez definida as rotas": o particípio que não concorda | falhou duas vezes; fora do programa | [v0.57](../v0.57/PLAN.md) |
| H1b | P1 | pacote da revisão cega com 30 pares ou mais (o atual tem 18) | READY, com a Skill da v0.56 | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| N16 | P1 | causa inventada pelo resumo só vira pergunta | tentado e recusado como falha; continua pergunta | [v0.54](../v0.54/PLAN.md#o-que-foi-medido-e-recusado) |
| N15 | P2 | com corte pedido, alegação que vira fato | READY, raro: 1 caso claro em 1.719 textos | herdado |
| N12 | P2 | explicação em tópicos sempre reprova | a lista numerada foi corrigida na v0.56; o resto continua READY (24 de 3.080 textos) | [v0.56](../v0.56/AUDIT.md) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| H3 | P2 | conversa, DF e vocabulário de 1932 a 1993 | BLOCKED (fonte) | [SOURCES](../v0.54/SOURCES.md) |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #183 8/8; PR #61; merge `8511a10`; tag e pre-release `v0.61.0rc1` |

## Log

- 27/12/2026: rodada aberta durante a segunda conferência da v0.60. Medir o N18 mostrou que o placar era só um caso de um defeito maior.
- 27/12/2026: conferência em 1.432 resumos nunca usados para a regra: passou nos seis critérios.
- 27/12/2026: a suíte mostrou que a regra ficava lenta em documento longo. Agora só o número que mudou de vizinhança é comparado com os outros; o resultado é idêntico em 2.529 comparações.
- 27/12/2026: CI manual [#183](https://github.com/Soturine/VozNativa/actions/runs/52117116824) sobre `1324121`: 8 de 8. Suíte local: 2.320 passaram, 4 puladas, nenhuma falha.
- 27/12/2026: PR #61 integrado em `8511a10`; tag e pre-release `v0.61.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.62 continua em `evolution/v0.62`.

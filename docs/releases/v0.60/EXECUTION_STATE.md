# v0.60: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.60`;
> 3. confirmar que o `git status` está limpo;
> 4. ler "Onde parou" e a "Fila", e retomar o primeiro item em andamento ou `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.59](../v0.59/EXECUTION_STATE.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 27/12/2026: abrir as versões seguintes sem perguntar |
| Alvo | o nome que está no lugar de outro (N20) |
| Base | a v0.59, ainda em conferência quando esta rodada abriu |
| Branch | `evolution/v0.60` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios, publicar qualquer dado dos documentos privados |

## Onde parou (27/12/2026)

A primeira conferência reprovou num critério, e a segunda tentativa está congelada no [PLAN.md](PLAN.md#segunda-tentativa). **Próximo passo:** rodar as 200 sessões e medir. As tarefas já estão em `v060-conf2/tasks.json`:

```
python -X utf8 scripts/experiments/v042_skill_real_text.py run --arm v60 --src . --tasks ../v012-integral-evidence/v060-conf2/tasks.json --work <pasta de trabalho> --out ../v012-integral-evidence/v060-conf2 --workers 4
python -X utf8 scripts/experiments/v060_names.py --old-src ../v059 --src . --tasks ../v012-integral-evidence/v060-conf2/tasks.json --out ../v012-integral-evidence/v060-conf2-report
python -X utf8 scripts/experiments/v060_names.py --old-src ../v059 --src . --tasks ../v012-integral-evidence/v04[2-9]-*/tasks.json --out ../v012-integral-evidence/v060-conf2-old
```

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N20 | P1 | troca entre nomes do próprio original passa sem pergunta | em conferência | [PLAN.md](PLAN.md) |
| N27 | P1 | num resumo pedido, a página pergunta pelo que saiu com a frase cortada | em conferência | [v0.59](../v0.59/PLAN.md) |
| N24 | P1 | "E. coli", "D. João", "et al. (2016)": a frase seguia e o programa a cortava | em conferência | [v0.58](../v0.58/PLAN.md) |
| N4 | P1 | `role_or_order_swapped` acusa troca de lado sem troca | em conferência | [v0.58](../v0.58/PLAN.md) |
| N26 | P2 | "uma vez definida as rotas": o particípio que não concorda | falhou duas vezes; fora do programa | [v0.57](../v0.57/PLAN.md) |
| H1b | P1 | pacote da revisão cega com 30 pares ou mais (o atual tem 18) | READY, com a Skill da v0.56 | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| N16 | P1 | causa inventada pelo resumo só vira pergunta | tentado e recusado como falha; continua pergunta | [v0.54](../v0.54/PLAN.md#o-que-foi-medido-e-recusado) |
| N15 | P2 | com corte pedido, alegação que vira fato | READY, raro: 1 caso claro em 1.719 textos | herdado |
| N18 | P2 | placar trocado ("3x1" → "3x2") não é falha com corte pedido | READY, raro: 11 trechos em 1.590 textos | herdado |
| N12 | P2 | explicação em tópicos sempre reprova | READY (24 de 3.080 textos; só 1 reprova por isso) | herdado |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| H3 | P2 | conversa, DF e vocabulário de 1932 a 1993 | BLOCKED (fonte) | [SOURCES](../v0.54/SOURCES.md) |
| E1 | P0 | qualificação final, uma CI manual, merge | depende do N20 e do merge da v0.59 | |

## Log

- 27/12/2026: rodada aberta durante as conferências da v0.58 e da v0.59.
- 27/12/2026: primeira conferência reprovou no critério 2 (+18 pontos, e o plano pedia +20). Três causas corrigidas; segunda tentativa congelada.

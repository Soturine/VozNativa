# v0.58: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.58`;
> 3. confirmar que o `git status` está limpo;
> 4. ler "Onde parou" e a "Fila", e retomar o primeiro item em andamento ou `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.57](../v0.57/EXECUTION_STATE.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 27/12/2026: abrir as versões seguintes sem perguntar |
| Alvo | fim de frase depois de inicial (N24) e a pergunta de troca de lado (N4) |
| Base | a v0.57, ainda em conferência quando esta rodada abriu |
| Branch | `evolution/v0.58` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios, publicar qualquer dado dos documentos privados |

## Onde parou (27/12/2026)

Código, testes e plano prontos. **Próximo passo:** a conferência do [PLAN.md](PLAN.md#conferência). A evidência fica em `v058-conf`, fora do Git:

```
python -X utf8 scripts/experiments/v058_sentences.py collect --out ../v012-integral-evidence/v058-conf
python -X utf8 scripts/experiments/v058_sentences.py points --old-src ../v057 --articles ../v012-integral-evidence/v056-pdfconf --out ../v012-integral-evidence/v058-conf
python -X utf8 scripts/experiments/v058_sentences.py sides --old-src ../v057 --tasks ../v012-integral-evidence/v056-conf2/tasks.json --out ../v012-integral-evidence/v058-conf
```

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N24 | P1 | "E. coli", "D. João", "et al. (2016)": a frase seguia e o programa a cortava | em conferência | [PLAN.md](PLAN.md) |
| N4 | P1 | `role_or_order_swapped` acusa troca de lado sem troca | em conferência | [PLAN.md](PLAN.md) |
| H1b | P1 | pacote da revisão cega com 30 pares ou mais (o atual tem 18) | READY, com a Skill da v0.56 | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| N16 | P1 | causa inventada pelo resumo só vira pergunta | tentado e recusado como falha; continua pergunta | [v0.54](../v0.54/PLAN.md#o-que-foi-medido-e-recusado) |
| N15 | P2 | com corte pedido, alegação que vira fato | READY, raro: 1 caso claro em 1.719 textos | herdado |
| N18 | P2 | placar trocado ("3x1" → "3x2") não é falha com corte pedido | READY, raro: 11 trechos em 1.590 textos | herdado |
| N20 | P2 | com corte pedido, troca entre nomes da própria notícia pode passar como pergunta | READY | 2 de 107 na [v0.53](../v0.53/AUDIT.md#limites) |
| N12 | P2 | explicação em tópicos sempre reprova | READY (24 de 3.080 textos; só 1 reprova por isso) | herdado |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| H3 | P2 | conversa, DF e vocabulário de 1932 a 1993 | BLOCKED (fonte) | [SOURCES](../v0.54/SOURCES.md) |
| E1 | P0 | qualificação final, uma CI manual, merge | depende do N24, do N4 e do merge da v0.57 | |

## Log

- 27/12/2026: rodada aberta durante as conferências da v0.56 e da v0.57.

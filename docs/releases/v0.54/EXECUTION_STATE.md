# v0.54: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.54`;
> 3. confirmar que o `git status` está limpo;
> 4. ler "Onde parou" e a "Fila", e retomar o primeiro item em andamento ou `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.53](../v0.53/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 26/12/2026: abrir a versão seguinte sem perguntar |
| Alvo | resumo certo reprovado por um "não", "deve" ou "pode" contado a mais ou a menos (N19) |
| Base | `2db9505`, registro da v0.53; produto `0.53.0rc1` |
| Branch | `evolution/v0.54` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios |

## Onde parou (27/12/2026)

O rascunho da regra foi recuperado da sessão anterior, medido correção por correção e reduzido a três. O que foi recusado, com os números, está no [PLAN.md](PLAN.md#o-que-foi-medido-e-recusado): não repetir sem hipótese nova.

**Próximo passo:** a conferência do [PLAN.md](PLAN.md#conferência), com o plano e o código já commitados. A pasta é `v054-conf`, na evidência fora do Git:

```
python -X utf8 scripts/experiments/v054_counted_words.py draw --evidence ../v012-integral-evidence --out ../v012-integral-evidence/v054-conf
python -X utf8 scripts/experiments/v042_skill_real_text.py run --src ../v054-old --arm v53 --tasks ../v012-integral-evidence/v054-conf/tasks.json --work ../v012-integral-evidence/v054-conf/work --out ../v012-integral-evidence/v054-conf --workers 8
python -X utf8 scripts/experiments/v051_moved_words.py natural --tasks ../v012-integral-evidence/v054-conf/tasks.json --out ../v012-integral-evidence/v054-conf/natural.json --limit 150
python -X utf8 scripts/experiments/v054_counted_words.py report --old-src ../v054-old --src . --out ../v012-integral-evidence/v054-conf
```

Uma sessão já gravada não é refeita: se a execução parar, o mesmo comando continua.

**Worktree desta rodada, a remover no fim:** `../v054-old` (a `0.53.0rc1`, em `2db9505`).

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N19 | P1 | com corte pedido, um "não", "deve" ou "pode" contado a mais ou a menos reprova resumo certo | em conferência | [PLAN.md](PLAN.md) |
| C1 | P1 | 480 notícias novas para as conferências | DONE | `evals/v054/NEWS_NINETEENTH_MANIFEST.json` |
| N16 | P1 | causa inventada pelo resumo só vira pergunta | tentado e recusado como falha; continua pergunta | [PLAN.md](PLAN.md#o-que-foi-medido-e-recusado) |
| N15 | P2 | com corte pedido, alegação que vira fato ("segundo a imprensa, teria contratado" → "contratou") | READY | raro em uso real: 1 caso claro em 1.719 textos entregues |
| N18 | P2 | placar trocado ("3x1" → "3x2") não é falha com corte pedido | READY, raro: 11 trechos com placar em 1.590 textos | [v0.53](../v0.53/AUDIT.md#limites) |
| N20 | P2 | com corte pedido, troca entre nomes da própria notícia pode passar como pergunta | READY | 2 de 107 na conferência da [v0.53](../v0.53/AUDIT.md#limites) |
| N9 | P1 | algumas respostas comparam e ainda escrevem "não comparei com o original" | READY, alvo da v0.55 | nas sessões reais da v0.51 à v0.54, 104 respostas de 1.287 que compararam negam ou diminuem a comparação, seja qual for o resultado dela. Hipótese: a frase pronta "Não comparei com o original pelo programa" no `SKILL.md` é copiada. Conserto a testar: tirar a frase e mandar rodar a comparação que faltou |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (se for defeito em uso real) | [v0.45](../v0.45/PLAN.md) |
| N12 | P2 | explicação em tópicos sempre reprova: numeração dos itens lida como número, título em maiúsculas como nome | READY (24 de 3.080 textos; só 1 reprova por isso) | 8 de 8 explicações nas conferências da v0.50 |
| S1 | P1 | site e README em inglês; exemplos de resumo, ciência e literatura; resultados até a 0.53 | DONE | `site/en/`, `README.EN.md`, `evals/test_v027_site.py`; conferido no Chrome, 1280 e 360 px |
| PP1 | P1 | medir documentos privados só nesta máquina | DONE: ferramenta e primeira medição, com autorização do autor; os defeitos achados são o alvo da v0.55 | [PRIVATE_PILOT.md](../../evaluation/PRIVATE_PILOT.md) |
| H3 | P2 | fontes para o atlas e a conversa | vocabulário amazônico de 1931 no atlas: DONE; o resto continua sem fonte | [SOURCES.md](SOURCES.md) |
| H1b | P1 | pacote da revisão cega com 30 pares ou mais (o atual tem 18) | READY, depois do N9, para usar a Skill nova | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | depende do N19 | |

## Log

- 27/12/2026: rodada aberta sobre o registro da v0.53, `2db9505`. O alvo saiu da contagem de causas nos textos entregues.
- 27/12/2026: medido que desligar a contagem de negação ou de modalidade perde erros verdadeiros demais. O caminho é tratar cada causa.
- 27/12/2026: rascunho das cinco correções recuperado e medido uma a uma; três ficam, e mais três hipóteses foram medidas e recusadas. Plano congelado antes do sorteio.
- 27/12/2026: site em duas línguas, com um `app.js` só; ferramenta do piloto privado, que só mostra totais; nova busca de fontes.

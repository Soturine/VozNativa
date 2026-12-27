# v0.56: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.56`;
> 3. confirmar que o `git status` está limpo;
> 4. ler "Onde parou" e a "Fila", e retomar o primeiro item em andamento ou `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.55](../v0.55/EXECUTION_STATE.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 27/12/2026: abrir as versões seguintes sem perguntar |
| Alvo | a resposta que nega a comparação feita (N9), o original que cita outra língua (N22) e duas fontes numa linha de PDF (PDF2) |
| Base | a v0.55, ainda em conferência quando esta rodada abriu |
| Branch | `evolution/v0.56` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios, publicar qualquer dado dos documentos privados |

## Onde parou (27/12/2026)

Código, testes e plano prontos. **Próximo passo:** a conferência do [PLAN.md](PLAN.md#conferência). A evidência fica em `v056-conf` e `v056-pdfconf`, fora do Git; `../v055` é a versão de comparação:

```
python -X utf8 scripts/experiments/v056_other_language.py draw --evidence ../v012-integral-evidence --out ../v012-integral-evidence/v056-conf
python -X utf8 scripts/experiments/v042_skill_real_text.py run --arm new --src . --tasks ../v012-integral-evidence/v056-conf/tasks.json --work <pasta vazia> --out ../v012-integral-evidence/v056-conf
python -X utf8 scripts/experiments/v042_skill_real_text.py run --arm old --src ../v055 --tasks ../v012-integral-evidence/v056-conf/tasks-old.json --work <pasta vazia> --out ../v012-integral-evidence/v056-conf
python -X utf8 scripts/experiments/v056_other_language.py report --old-src ../v055 --src . --out ../v012-integral-evidence/v056-conf
python -X utf8 scripts/experiments/v056_other_language.py replies --out ../v012-integral-evidence/v056-conf
python -X utf8 scripts/experiments/v055_pdf_pairs.py collect --dir ../v012-integral-evidence/v056-pdfconf --take 40
```

As sessões gravadas não rodam de novo, e a coleta continua de onde parou.

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N9 | P1 | resposta que compara e diz que não comparou | em conferência | [PLAN.md](PLAN.md) |
| N22 | P1 | original com trechos em outra língua | em conferência | [PLAN.md](PLAN.md) |
| PDF2 | P1 | duas fontes do mesmo tamanho numa linha de PDF, e "fi" com os bytes trocados | em conferência | [PLAN.md](PLAN.md) |
| H1b | P1 | pacote da revisão cega com 30 pares ou mais (o atual tem 18) | READY, depois do N9 | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| N23 | P2 | "devido o atraso", "a séculos" (há) e concordância que o `diagnose` não vê ("os mesmo sistema", "uma vez definida as rotas") | READY | sentenças inventadas |
| N16 | P1 | causa inventada pelo resumo só vira pergunta | tentado e recusado como falha; continua pergunta | [v0.54](../v0.54/PLAN.md#o-que-foi-medido-e-recusado) |
| N15 | P2 | com corte pedido, alegação que vira fato | READY, raro: 1 caso claro em 1.719 textos | herdado |
| N18 | P2 | placar trocado ("3x1" → "3x2") não é falha com corte pedido | READY, raro: 11 trechos em 1.590 textos | herdado |
| N20 | P2 | com corte pedido, troca entre nomes da própria notícia pode passar como pergunta | READY | 2 de 107 na [v0.53](../v0.53/AUDIT.md#limites) |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (se for defeito em uso real) | [v0.45](../v0.45/PLAN.md) |
| N12 | P2 | explicação em tópicos sempre reprova | READY (24 de 3.080 textos; só 1 reprova por isso) | herdado |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| H3 | P2 | conversa, DF e vocabulário de 1932 a 1993 | BLOCKED (fonte) | [SOURCES](../v0.54/SOURCES.md) |
| E1 | P0 | qualificação final, uma CI manual, merge | depende dos três primeiros e do merge da v0.55 | |

## Log

- 27/12/2026: rodada aberta durante a conferência da v0.55. Os alvos vieram da fila dela e da leitura das falhas da v0.54.
- 27/12/2026: o ensaio com 60 pedidos já usados achou mais dois defeitos, corrigidos antes do plano: a página que dizia "não está no original" do que está numa citação, e "art. 53" fora do "artigo 53".

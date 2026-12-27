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

**Publicado:** a `0.53.0rc1` está na `main`, com tag e pre-release. Nada dela está pendente.

**Nesta branch:** só ferramentas de medida e este documento. O `compare` ainda é o da `0.53.0rc1`: não há regra nova, plano congelado nem conferência.

**O defeito, medido.** Em 1.590 textos encurtados das conferências da v0.47 à v0.53, 270 reprovam, e 99 deles só por essa contagem. Li os das quatro conferências mais recentes: quase todos são alarme falso.

| Causa | Exemplo |
|---|---|
| o resumo avisa o que falta no texto | "O texto não informa outros desdobramentos." |
| a frase estava entre aspas na notícia, e o `compare` não conta palavra dentro de citação | "deverá ter os resultados", "não foi um movimento espontâneo" |
| a notícia diz a mesma coisa duas vezes, e o resumo uma | "nenhuma pessoa vacinada morreu da doença" |
| a frase saiu com o corte, mas o assunto dela continua no texto | "a previsibilidade necessária ao ambiente de negócios" |

**O que já se sabe que não serve:** deixar de reprovar pela contagem. Nos textos que hoje passam, com uma palavra alterada:

| | hoje | sem contar negação | sem contar modalidade |
|---|---|---|---|
| textos entregues reprovados (1.590) | 270 | 233 | 219 |
| "não" posto que reprova (2.516) | 2.229 | 1.760 | 2.229 |
| "não" tirado que reprova (723) | 503 | 401 | 503 |
| "talvez" posto que reprova (1.994) | 1.314 | 1.314 | 29 |
| "pode" trocado por "deve", ou o contrário, que reprova (415) | 306 | 306 | 10 |

**Próximo passo:** tratar as quatro causas uma a uma em `_words_followed_their_clause` e `_uses` (`voznativa/compare.py`), medindo cada uma contra a versão publicada:

```
python -X utf8 scripts/experiments/v054_counted_words.py why --src . --evidence ../v012-integral-evidence
python -X utf8 scripts/experiments/v054_counted_words.py read --src . --evidence ../v012-integral-evidence --out ../v012-integral-evidence/v054-dev/new.json
python -X utf8 scripts/experiments/v054_counted_words.py count --old ../v012-integral-evidence/v054-dev/old.json --new ../v012-integral-evidence/v054-dev/new.json
```

Depois: testes com frases inventadas, `PLAN.md` com critérios, commit, sorteio e conferência, nessa ordem.

**Em andamento fora do Git:** a coleta de 480 notícias novas (`scripts/v054_build_conference_corpora.py`), que leva cerca de uma hora. Sem ela não há conferência: restam 7 notícias do tamanho usado. O manifesto entra em `evals/v054/` quando a coleta terminar. Se ela tiver parado, rode o script de novo; ele recomeça do início.

**Worktrees desta rodada, a remover no fim:** `../v054-old` (a `0.53.0rc1`, em `2db9505`) e `../v054-corpus` (a coleta).

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N19 | P1 | com corte pedido, um "não", "deve" ou "pode" contado a mais ou a menos reprova resumo certo | em desenvolvimento | "Onde parou", acima |
| C1 | P1 | 480 notícias novas para as conferências | em andamento | `scripts/v054_build_conference_corpora.py` |
| N16 | P1 | causa inventada pelo resumo só vira pergunta | READY | [v0.52](../v0.52/AUDIT.md#limites) |
| N15 | P2 | com corte pedido, alegação que vira fato ("segundo a imprensa, teria contratado" → "contratou") | READY | raro em uso real: 1 caso claro em 1.719 textos entregues |
| N18 | P2 | placar trocado ("3x1" → "3x2") não é falha com corte pedido | READY | [v0.53](../v0.53/AUDIT.md#limites) |
| N20 | P2 | com corte pedido, troca entre nomes da própria notícia pode passar como pergunta | READY | 2 de 107 na conferência da [v0.53](../v0.53/AUDIT.md#limites) |
| N9 | P2 | algumas respostas comparam e ainda escrevem "não comparei com o original" | READY | [v0.49](../v0.49/AUDIT.md#limites) |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (se for defeito em uso real) | [v0.45](../v0.45/PLAN.md) |
| N12 | P2 | explicação em tópicos sempre reprova: numeração dos itens lida como número, título em maiúsculas como nome | READY (24 de 3.080 textos; só 1 reprova por isso) | 8 de 8 explicações nas conferências da v0.50 |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | depende do N19 | |

## Log

- 27/12/2026: rodada aberta sobre o registro da v0.53, `2db9505`. O alvo saiu da contagem de causas nos textos entregues.
- 27/12/2026: medido que desligar a contagem de negação ou de modalidade perde erros verdadeiros demais. O caminho é tratar cada causa.

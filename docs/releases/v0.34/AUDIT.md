# Auditoria da v0.34

A rodada tinha um alvo: dois avisos do `diagnose` que erram em texto publicado, o de "ter" por "haver" e o de "para mim" antes de infinitivo. **As duas regras foram reprovadas na conferência e nada entra no produto.** O código continua o da `0.33.0rc1`.

O [plano](PLAN.md) foi fixado em `a1fa4d2`, o código em `a1cbb06` e a leitura em `ed05816` ([rótulos](../../../evals/v034/LABELS.json)), nesta ordem. A evidência bruta fica em `../v012-integral-evidence/v034-*`, com selo de hashes.

## O que a varredura mostrou antes

**Correções automáticas:** em 4,45 milhões de palavras, fora a palavra repetida, 15 casos distintos. Catorze estão certos, e um cai numa frase em espanhol. Não há outro alvo nelas.

## Conferência

Uma vez, código congelado contra o novo, em 492 avisos lidos antes. As fontes são artigos da Wikipédia e páginas de discussão entre editores.

| Critério | Limite | Resultado | |
|---|---|---|---|
| 1. "ter", artigos: falsos que somem | 97% | 149 de 149 | cumprido |
| 2. "ter", discussão: falsos que somem | 90% | 71 de 72 (98,6%) | cumprido |
| 3. "ter": certos que continuam | 50% | 16 de 79 (20,3%) | **reprovado** |
| 4. "ter": precisão do que resta | 75% | 16 de 17 (94,1%) | cumprido |
| 5. "para mim": falsos que somem | 85% | 89 de 162 (54,9%) | **reprovado** |
| 5. "para mim": certos que continuam | 80% | 29 de 30 (96,7%) | cumprido |
| 6. avisos novos | nenhum | nenhum | cumprido |
| 7. conjuntos já lidos | — | NOT_RUN | a mudança já tinha saído |

## O que se aprendeu

**O aviso de "ter" depende do tipo de texto, não da frase.** O código de hoje acerta 1 de 150 em artigos e 78 de 150 em conversa. Em artigo, "Tem três filhos" fala de alguém. Em conversa, "Tem um limite?" quer dizer "há". A frase sozinha é a mesma.

**"Para mim" tem um terceiro uso** que o desenvolvimento não mostrava: a opinião em começo de oração ("Para mim, apagar isso é um absurdo", muitas vezes sem a vírgula). Além disso, a regra atual lê "qualquer", "super" e "cantor" como infinitivos.

## Por que não houve segunda tentativa

O mandato permite duas. Antes de abrir outra fonte, testei uma versão mais larga das regras **nestes mesmos 492 casos**, onde ela tem toda a vantagem:

| | Mínimo | No desenvolvimento |
|---|---|---|
| "ter", artigos: falsos que somem | 97% | 141 de 149 (94,6%) |
| "ter": certos que continuam | 50% | 38 de 79 (48,1%) |
| "para mim": certos que continuam | 80% | 16 de 30 (53,3%) |

Se ela não passa onde foi ajustada, não passaria em texto novo.

## Decisão que cabe ao mantenedor

O critério 3 pesava os avisos certos perdidos. Nenhum dos dois avisos muda o texto: são sugestões de estilo. Para o de "ter", há três caminhos:

| Caminho | O que acontece | Medido aqui |
|---|---|---|
| deixar como está | quase todo aviso em artigo é falso | 79 certos em 300 avisos |
| avisar só com sinal claro ("Tem gente que…", "Tem alguém aí?") | somem 220 de 221 falsos, e 63 de 79 certos | 16 certos em 17 avisos |
| retirar o aviso | nenhum falso e nenhum certo | — |

Recomendo o segundo; o código está em `a1cbb06`. Não o adoto sozinho, porque seria baixar um critério depois de ver o resultado.

## O que esta rodada não prova

Quem leu e rotulou os avisos foi o agente que escreveu o código, e na dúvida o aviso contou como certo. As duas fontes são da Wikipédia. Não houve revisão humana.

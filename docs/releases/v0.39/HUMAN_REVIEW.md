# Revisão humana cega (H1): pacote renovado

**Estado:** `BLOCKED (pessoas)`. O pacote está pronto; nenhuma pessoa respondeu, e o agente não responde.

O pacote da [v0.24](../v0.24/HUMAN_REVIEW.md) comparava versões que já saíram de uso. Este traz 18 pares de textos feitos com o código da v0.39, em tarefas mais difíceis: relatório, resumo, fala entre aspas, e-mail formal, carta antiga e estudo explicado para leigo. As instruções, as três perguntas e a mensagem para enviar são as mesmas.

| Arquivo, em `../v012-integral-evidence/v039-human/enviar/` | Para quem |
|---|---|
| `revisao-cega.html` | duas pessoas ou mais, de fora do projeto |
| `pedidos-novos.html` (H2) | outra pessoa, também de fora |

**Nunca envie `tasks.json`**, que fica na pasta de cima: ele diz qual versão é de quem.

Para ler as respostas: `python scripts/human_review_package.py summary --tasks ../v012-integral-evidence/v039-human/tasks.json respostas-1.json respostas-2.json`.

São 18 pares, abaixo dos 30 que o protocolo pede para dar proporção: servem para achar problemas, não para concluir quem escreve melhor. O holdout do H2 completa o número.

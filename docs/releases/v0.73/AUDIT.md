# Auditoria da v0.73

O `compare` confere se a reescrita diz o mesmo que o original. Troquei uma palavra pela oposta em 42 frases, nos dois sentidos. Em 41 das 84 trocas ele não disse nada.

## O que muda para quem usa

O `compare` passa a perguntar se o sentido virou:

| Original | Reescrita |
|---|---|
| O vereador votou **a favor** da obra da ponte. | O vereador votou **contra** a obra da ponte. |
| O júri considerou o réu **culpado** do furto. | O júri considerou o réu **inocente** do furto. |
| A peça foi **mal** recebida pelo público. | A peça foi **bem** recebida pelo público. |
| O documento é **verdadeiro**, disse o perito. | O documento é **falso**, disse o perito. |
| O caminho da serra é **seguro** à noite. | O caminho da serra é **perigoso** à noite. |

É pergunta, não falha: o texto fica em `review_required`, e uma pessoa ou um juiz decide.

Ele se cala quando a reescrita diz o mesmo de outro jeito: "mais caro" e "menos barato", ou os dois lados que trocam junto com a palavra.

Um defeito antigo também saiu. Quando o original trazia uma data em inglês dentro de um trecho em inglês, a mensagem de um aviso podia mudar de uma execução para outra. Agora a mesma entrada dá sempre a mesma resposta.

## Resultado

Usei 2.059 reescritas que sessões reais entregaram em rodadas anteriores, com o original de cada uma. Nenhuma tinha sido lida para esta regra.

| | Limite | Resultado |
|---|---|---|
| reescritas com pergunta nova e errada | 10 | **2** |
| reescritas que passam a falhar | 0 | **0** |
| trocas plantadas que o programa aponta | 85% | **1.434 de 1.609, ou 89%**; antes, 493, ou 31% |

Uma das duas perguntas erradas vinha de um erro de digitação do original e foi corrigida depois.

## Limites

- Só os pares da lista são vistos. As trocas plantadas usam a mesma lista: a medida diz se a regra acha o lugar, não se a lista basta.
- O oposto dito com outras palavras continua invisível: "ganhou" por "voltou de mãos vazias".
- Os textos são quase todos notícias.
- Quem leu as perguntas foi quem escreveu a regra.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

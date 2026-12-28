# Auditoria da v0.78

Esta versão cuida de textos curtos: a frase sozinha que alguém cola no programa e o jeito de escrever em mensagem.

## O que muda para quem usa

O `diagnose` passa a apontar:

| no texto | a forma certa | como |
|---|---|---|
| Chego amanhã **as** 8h. | às | sugestão |
| **Segue** os links da aula. | Seguem | sugestão |
| **Ola** Maria, tudo bem? | Olá | sugestão |
| Ele **nao** veio. | não | nota |
| Ele anda por **ai**. | aí | nota |

A falta de acento é nota desde a [v0.76](../v0.76/AUDIT.md): o aviso mostra o lugar e diz a forma, mas não a traz pronta para aplicar.

Nada muda sozinho.

Até aqui, uma frase sozinha não recebia aviso de acento, porque podia estar em outra língua. Agora recebe, se terminar com ponto, exclamação ou interrogação e se todas as outras palavras forem do português que o programa conhece.

## Resultado

Em textos que ninguém tinha lido para estas regras, na segunda conferência:

| | Errados | |
|---|---|---|
| "as 8h" | 3 de 60 | 5% |
| "por ai", "e ai" | 4 de 60 | 7% |
| "segue os links" | 0 de 1 | medida muito pequena |
| frase curta sozinha | 0 de 3 | medida muito pequena |
| frases em seis outras línguas com sugestão nova | 0 de 1.500 | |

De 1.000 frases curtas de que tirei todos os acentos, o programa aponta 528. A v0.77 apontava 473.

## O que falhou e ficou fora

- **"Agente vai"**: 1 erro em 5 na primeira conferência e 1 em 3 na segunda. "Agente" também é uma profissão.
- **"Esta tudo certo"**: 1 erro em 6 ("Esta bem-sucedida insurreição").

## Limites

- Frase sem ponto no fim continua sem aviso de acento.
- Sem os acentos, quase metade das frases curtas ainda passa sem nenhum aviso.
- As conversas são de editores da Wikipédia, não de WhatsApp.
- Quem leu os achados foi quem escreveu as regras.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

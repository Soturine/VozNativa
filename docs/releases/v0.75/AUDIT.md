# Auditoria da v0.75

Esta versão cuida de descuidos em que duas palavras vizinhas não combinam ("sua mensagens") e de 91 palavras escritas errado que o programa ainda não conhecia ("felismente", "intinerário", "reinvindicar").

## O que muda para quem usa

O `diagnose` passa a sugerir:

| no texto | sugestão |
|---|---|
| Li **sua** mensagens ontem. | suas |
| Embora ele **é** novo, sabe muito. | seja |
| Vieram **bastante** pessoas. | bastantes |
| **As** milhares de cartas chegaram. | Os |
| Moro aqui **a** quatro anos. | há |
| **Felismente**, deu certo. | Felizmente |

Nada muda sozinho.

## Resultado

Em páginas que ninguém tinha lido para estas regras:

| | Errados | |
|---|---|---|
| "sua mensagens" | 1 de 101 | 1% |
| "as milhares de cartas" | 1 de 36 | 3% |
| "bastante pessoas" | 1 de 25 | 4% |
| "embora ele é" | 3 de 63 | 5% |
| "moro aqui a quatro anos" | 1 de 14 | 7% |
| palavras escritas errado | 0 de 58 | 0% |

De 1.647 formas oferecidas e aplicadas, o `compare` não reprovou nenhuma fora de citação.

A sugestão para "embora ele é" falhou na primeira conferência, com 7 erros em 61. Corrigi as causas e medi de novo em páginas novas.

## Limites

- O programa vê 126 de 150 casos plantados de "sua mensagens", 55 de 85 de "bastante pessoas" e os 44 de "embora ele é".
- Quem leu os achados foi quem escreveu as regras.
- Os textos são da Wikipédia. Redação de escola e e-mail não foram medidos.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

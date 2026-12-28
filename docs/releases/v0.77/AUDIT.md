# Auditoria da v0.77

Esta versão cuida de palavras que pedem outra e não a recebem: "não sei **porque** ele saiu", "a cidade **que** eu moro", "os **mesmo** critérios".

## O que muda para quem usa

O `diagnose` passa a sugerir:

| no texto | sugestão |
|---|---|
| Não sei **porque** a loja fechou. | por que |
| Quero entender o **porque**. | porquê |
| A cidade **que** eu moro é pequena. | em que |
| Os dados **que** dispomos são antigos. | de que |
| Os **mesmo** critérios valem para todos. | mesmos |
| Ela pode **vim** amanhã. | vir |
| A atriz, **cuja** foi premiada, saiu. | que |
| **Segue abaixo** os nomes. | Seguem abaixo |
| A votação terminou **a** muito tempo. | há |

Nada muda sozinho.

O `compare` tinha um defeito. Quem corrigia "não sei porque a loja fechou" recebia reprovação, como se a causa tivesse sumido do texto. Agora ele lê "não sei porque" como pergunta. Causa que some de verdade continua reprovando.

## Resultado

Em páginas que ninguém tinha lido para estas regras, na segunda conferência:

| | Errados | |
|---|---|---|
| "não sei porque" | 6 de 95 | 6% |
| "a cidade que eu moro" | 3 de 71 | 4% |
| "a atriz, cuja foi premiada" | 1 de 29 | 3% |
| "os mesmo critérios" | 0 de 43 | 0% |
| "a pouco tempo", "segue abaixo", "pode vim" | 0 de 12 | poucos casos |

Na primeira conferência, "cuja" falhou, com 5 erros em 23 ("o dito cujo", "o Hotel Cujas"). Corrigi as causas e medi de novo em páginas novas.

De 1.112 formas oferecidas e aplicadas, o `compare` não reprovou nenhuma fora de citação.

## Limites

- Em Portugal, "não sei porque é que…" é a grafia usual. O programa segue a norma brasileira e sugere "por que".
- "As famílias que precisam" fica sem aviso: quem precisa pode ser a família.
- Quem leu os achados foi quem escreveu as regras.
- Os textos são da Wikipédia. Redação de escola e e-mail não foram medidos.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

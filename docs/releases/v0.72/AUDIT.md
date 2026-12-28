# Auditoria da v0.72

Das 127 frases com descuidos do dia a dia escritas para a v0.70, o programa ainda se calava em 73. Boa parte é questão de gosto ou de registro. Esta versão cuida das que têm resposta certa na própria frase.

## O que muda para quem usa

O `diagnose` passa a sugerir:

| no texto | sugestão |
|---|---|
| Há **casos onde** a regra falha. | em que |
| Não **foi eu** que abri a porta. | fui |
| Gravei as músicas **que** você gosta. | de que |
| A sala ficou **meia** escura. | meio |
| Era gente **mal educada**. | mal-educada |
| Foi um **mal entendido**. | mal-entendido |
| A campanha foi **mal sucedida**. | malsucedida |

Nada muda sozinho. Em texto informal, as quatro primeiras não contam como erro: são comuns na fala. Perto de grafia antiga, "meia" e "onde" se calam.

O aviso de "preferir… do que" se cala quando a frase compara duas coisas: "Prefiro um livro mais curto do que este" está certo.

O `compare` lê "mal sucedida" e "malsucedida" como a mesma palavra. Antes ele pedia revisão dessa troca.

## Resultado

Em páginas que ninguém tinha lido para estas regras:

| | Errados | |
|---|---|---|
| "casos onde", "época onde" | 5 de 58 | 8,6% |
| "as músicas que você gosta" | 1 de 23 | 4% |
| "mal educada", "mal entendido" | 1 de 48 | 2% |
| "foi eu que" | 0 de 26 | 0% |
| "meia escura" | 0 de 1 | medida muito pequena |

"Casos onde" e "que você gosta" tinham reprovado na primeira tentativa. A tabela traz a segunda, em textos novos.

**Uma forma ficou de fora.** Oferecer "ao" no lugar de "do que", em "prefiro o chá do que o café", errou nas duas tentativas. O aviso continua, sem dizer a forma.

De 1.510 formas oferecidas e aplicadas, o `compare` só reprovou 57, todas dentro de citação, onde nada deve mudar.

## Limites

- "Meia escura" apareceu uma vez só nos textos lidos.
- Nomes de obra enganam a regra de "onde": "a série *Um Dia* onde".
- Quem leu os achados foi quem escreveu as regras.
- Os textos são da Wikipédia. Redação de escola e e-mail não foram medidos.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

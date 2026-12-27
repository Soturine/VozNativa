# Auditoria da v0.52

Um resumo que nega o que o original afirma, ou afirma o que ele nega, agora reprova na maioria das vezes em que antes passava.

## O que muda para quem usa

Com corte pedido (`compare --shorten-request`), o `compare` procura a mesma afirmação nos dois textos, em vez de só contar os "não":

- "será necessário contratar" → "**não** será necessário contratar": reprovado, "o texto nega o que o original afirma";
- "não podem ir ao forno" → "podem ir ao forno": reprovado, "o texto afirma o que o original nega";
- "admitiu ser o autor" → "negou ser o autor": também.

A página simples (`--plain`) mostra as duas frases lado a lado. Sem pedido de corte, nada muda.

## Resultado

Plano, critérios e regra foram para o repositório antes do sorteio ([PLAN](PLAN.md)). São 160 notícias que nenhuma rodada tinha usado, com um resumo e um e-mail de cada uma, escritos em sessões reais pela Skill da 0.51.

| | 0.51 | 0.52 |
|---|---|---|
| afirmação invertida por outro modelo, com redação própria (95) | 68 | **82** |
| "não" posto numa frase (425) | 330 | **393** |
| "não" tirado de uma frase (102) | 46 | **70** |
| textos entregues reprovados (243) | 43 | 44 |
| tempo do `compare` | 24,9 s | 26,5 s |

A "relação de causa negada", perda que a v0.51 deixou, volta a reprovar no caso conhecido ("está ligado a" → "não tem relação com").

## Limites

- **Um terço dos "não" tirados ainda passa sem falha**, e 13 das 95 inversões do modelo também.
- A regra reprova uma paráfrase certa: "não entendem tanto quanto imaginavam" → "entendem menos do que imaginavam".
- **Alegação que vira fato** ("segundo a imprensa, teria contratado" → "contratou") e **causa inventada** continuam só como pergunta. São o próximo alvo.
- São só notícias, um único modelo escreveu as sessões e as inversões, e quem leu os alarmes foi quem escreveu a regra.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

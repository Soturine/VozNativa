# Auditoria da v0.54

Um resumo certo reprova menos por causa de um "não" contado a mais. O ganho é pequeno: 8 de 493 textos.

## O que muda para quem usa

Com corte pedido (`compare --shorten-request`):

- **o que o original traz entre aspas também conta como dito.** Se a notícia cita que "não existe nenhuma indicação aprovada", o resumo pode dizer isso sem aspas;
- **o aviso sobre o próprio texto não é um fato novo**: "o texto não informa o preço";
- **"não só" e "mais do que nunca" podem sair** sem que pareçam uma negação perdida. Já "a neve não só chegou" → "a neve não chegou" agora reprova.

Sem pedido de corte, nada muda.

Fora do `compare`:

- a [página do projeto](https://soturine.github.io/VozNativa/en/) e o [README](../../../README.EN.md) têm versão em inglês, com exemplos novos respondidos pelo próprio programa;
- o atlas ganhou um vocabulário amazônico de 1931, a primeira fonte datada depois de 1928 ([SOURCES](SOURCES.md));
- há um modo de medir documentos privados na própria máquina, do qual só saem totais ([PRIVATE_PILOT](../../evaluation/PRIVATE_PILOT.md)).

## Resultado

250 textos que nenhuma sessão tinha usado, pela primeira vez de quatro gêneros, com um resumo e uma mensagem de cada um, escritos em sessões reais pela Skill da 0.53 ([PLAN](PLAN.md)).

| | 0.53 | 0.54 |
|---|---|---|
| textos entregues reprovados (493) | 83 | **75** |
| texto reprovado só na versão nova | — | 0 |
| alteração plantada que deixa de ser apontada (das 1.480 que a 0.53 aponta) | — | 0 |
| sentido virado por um modelo que deixa de ser apontado (dos 62 que a 0.53 aponta) | — | 0 |
| tempo do `compare` | 10,58 s | 10,37 s |

Li os oito textos liberados ao lado do original. Cada "não", "pode" e "deve" deles está lá.

## Limites

- **O ensaio reprova mais**: 23 de 79 resumos, contra 5 de 79 do discurso. São amostras pequenas, e as causas ainda não foram lidas.
- **Causa inventada pelo resumo continua sendo só pergunta.** Das causas viradas por um modelo, 5 de 50 reprovam.
- Um único modelo escreveu as sessões e outro virou o sentido; quem leu os textos foi quem escreveu a regra.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

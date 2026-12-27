# Plano da v0.63: o valor que o original tem, escrito de outro jeito

Aberta em 27/12/2026, por ordem permanente do mantenedor. Este plano foi gravado antes de a conferência rodar.

## O defeito

O item N28 da fila. De 2.797 resumos entregues por sessões reais, 404 reprovam. Li 60 dessas reprovações, sorteadas, e boa parte é por um valor que "não está no original", mas está:

| no original | no resumo |
|---|---|
| 8 outubro de 2008 | 8 de outubro de 2008 |
| setembro/2024 | setembro de 2024 |
| 1 175 casos | 1.175 casos |
| 23,3/100.000 | 23,3 por 100 mil |
| Projeto de Lei 370/21 | PL 370/21 |
| 8:30h | 8h30 |
| June 6th, 2011 | 6 de junho de 2011 |

Reprovar o texto certo faz a pessoa consertar o que não está errado, e tira o peso das reprovações que importam.

## A mudança

Antes de reprovar por um valor novo ou perdido, o `compare` pergunta se o original o diz em outra forma (`voznativa/stated.py`). Há três respostas:

- **diz, e com as mesmas palavras em volta:** não há alerta;
- **diz só as partes, um número próximo ou o número sem a unidade:** vira pergunta. "Agosto de 2024" quando o original traz "agosto" e "2024" separados; "31 mil" para 31.199; "49 anos" para "Eduardo, 49,"; "os dois estados" para dois estados citados;
- **não diz:** continua reprovando. Unidade trocada ("14 dias" por "14 horas"), dia de uma data com mês de outra e número que ninguém escreveu ficam aqui.

## Desenvolvimento

2.797 resumos das v0.51 a v0.60, com 6.388 erros plantados.

| | antes | depois |
|---|---|---|
| textos entregues que reprovam | 404 | 317 |
| textos que passam a reprovar | — | 0 |
| número, unidade, dia, mês ou ano que ninguém escreveu, e que reprova por isso | 5.547 | 5.533 |
| o mesmo, e que recebe ao menos uma pergunta | 5.818 | 5.818 |
| número do original posto no lugar de outro, e notado | 487 de 490 | 483 de 490 |

Li 60 dos valores que deixam de dar alerta, sorteados. Todos estão certos.

## Conferência

Depois deste commit, `v063_stated.py`, em textos nunca usados para esta regra:

- **com corte pedido:** as sessões novas da v0.62 e os resumos das v0.42 a v0.49, cerca de 1.470 textos;
- **sem corte pedido:** os textos corrigidos ou melhorados das v0.42 a v0.49, cerca de 1.260.

### Critérios

1. Textos com corte que reprovam: pelo menos **15% a menos**. Texto que passa a reprovar: **zero**, com e sem corte.
2. Valor aceito sem alerta e que está **errado**: no máximo **1%** de até 150 sorteados, que leio um a um.
3. Número, unidade, dia, mês ou ano que ninguém escreveu: continua a reprovar em pelo menos **99%** dos casos em que reprovava, e nenhum fica sem nenhum aviso novo.
4. Número do original no lugar de outro: notado em pelo menos **98%** dos casos em que era.
5. Tempo do `compare`: no máximo **5%** a mais, em tempo de processador, nas duas ordens.

Se um critério falhar, a mudança sai ou tem uma segunda tentativa com textos novos.

## Primeira conferência: reprovou no critério 4

1.470 resumos com corte pedido e 1.262 textos corrigidos ou melhorados, sem corte.

| critério | limite | resultado | |
|---|---|---|---|
| 1. textos que reprovam | 15% a menos; nenhum novo | 262 → 218 (−16,8%); nenhum novo; sem corte, 118 → 118 | passou |
| 2. valor aceito e errado | 1% | não cheguei a ler: o critério 4 já tinha falhado | — |
| 3. valor que ninguém escreveu continua a reprovar | 99% | 3.237 de 3.244; todos com aviso | passou |
| 4. número no lugar de outro, e notado | 98% | 268 de 274: 97,8% | **falhou** |

A causa: quando o original tem os dois números na mesma frase ("em 119 cidades; nevou em pelo menos 50 delas"), eu comparava as palavras da frase inteira, que são as mesmas para os dois. A suíte inteira, que eu só rodei depois de gravar o plano, mostrou outros doze erros: "512 MB" aceito por "512 GB", "1x0" por "0x1", "duas horas" por "duas horas e meia".

### Segunda tentativa

Congelada neste commit. O que mudou:

- quem decide se o número conta a mesma coisa são as **quatro palavras de cada lado**, não a frase. Se só a frase combina, é pergunta. Se nem ela, continua reprovando;
- o valor que só existe num trecho em outra língua continua sendo pergunta, como na v0.56;
- unidade em letras ("MB", "kWh", "m²"), placar, meia hora e segundos só valem se forem os mesmos;
- um valor que tomou o lugar de outro que sumiu continua reprovando ("oito por mês" onde eram 300).

Em todos os 4.267 textos já usados: 666 → 547 reprovações, nenhuma nova; número no lugar de outro notado em 1.216 de 1.218 casos.

Os critérios são os mesmos cinco, em textos novos: 400 sessões, um resumo e uma mensagem de cada um de 200 artigos do Global Voices que nenhuma rodada usou e que têm quatro números ou mais (`v060_draw.py --numbers 4 --texts 200 --seed 63`). O sorteio foi feito, e nenhum texto foi lido. A parte sem corte é repetida nos mesmos 1.262 textos, só para ver se algo piorou.

Se um critério falhar de novo, a mudança sai.

## Resultado da segunda tentativa: passou

400 sessões novas, uma mensagem e um resumo de cada um de 200 artigos nunca usados; 366 ficaram mais curtos que o artigo e entram na conta.

| critério | limite | resultado |
|---|---|---|
| 1. textos que reprovam | 15% a menos; nenhum novo | 50 → 41 (−18%); nenhum novo; sem corte, 118 → 118 em 1.262 |
| 2. valor aceito e errado | 1% de até 150 | nenhum em 49, que é tudo o que houve |
| 3. valor que ninguém escreveu continua a reprovar | 99% | 1.277 de 1.279; todos com aviso |
| 4. número no lugar de outro, e notado | 98% | 106 de 106 |
| 5. tempo do `compare` | +5% | +3,1% e +1,3%, em tempo de processador, nas duas ordens |

A amostra do critério 2 é menor do que eu esperava. Com 49 leituras sem erro, uma taxa de erro de até 6% ainda seria possível.

## O que foi medido e recusado

Depois desta mudança, 333 de 3.023 resumos já usados ainda reprovam. Procurei a próxima causa e testei cinco ideias. Nenhuma entrou.

| ideia | textos certos liberados | erros plantados que deixam de reprovar | decisão |
|---|---|---|---|
| "não", "pode" ou "deve" a mais só reprova se o original faz a mesma afirmação sem ele | 21 de 174 | 189 de 2.588 "não" e 522 de 1.571 "talvez" | recusada |
| o mesmo, só quando a oração do original já nega ou duvida com outra palavra | 5 de 174 | 69 de 2.588 e 122 de 1.571 | recusada |
| "não" dito num trecho em outra língua, sem exigir palavras parecidas | 8 de 333 | 28 de 11.217 | ganho pequeno demais para uma regra |
| "a Justiça", "a União" e "a Corte", sozinhas, viram pergunta | com a de baixo, 6 de 105 | 45 de 91 órgãos trocados | recusada |
| fala traduzida entre aspas vira pergunta | (somada à de cima) | 21 de 1.008 falas inventadas e 10 de 289 alteradas | ganho pequeno demais |

O que sobra está espalhado por muitas causas pequenas, e afrouxar a regra custa mais do que rende.

## O que isso não prova

- Os erros são plantados por programa. Quantos um modelo comete sozinho, isto não mede.
- Quem lê os valores aceitos é quem escreveu a regra.
- Nome e citação que o original tem em outra forma ou em outra língua continuam reprovando em parte dos casos.

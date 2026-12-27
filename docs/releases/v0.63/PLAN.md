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

## O que isso não prova

- Os erros são plantados por programa. Quantos um modelo comete sozinho, isto não mede.
- Quem lê os valores aceitos é quem escreveu a regra.
- Nome e citação que o original tem em outra forma ou em outra língua continuam reprovando em parte dos casos.

# v0.28: adendo ao plano (24/12/2026)

Escrito no desenvolvimento, **antes** de listar, ler ou medir qualquer conjunto de conferência. O [plano](PLAN.md) continua valendo no que não muda aqui.

## Uma aspa de abrir no fim da linha

A notícia `xo-0010` fecha uma fala com o sinal de abrir: `... às eleições presidenciais. “`, e a fala seguinte começa no outro parágrafo. O sinal era lido como abertura e as duas falas se juntavam pela ponta errada. Um sinal de abrir sem nada depois dele na linha, e com texto antes, passa a fechar. Nos 4.944 textos já lidos, só esse muda.

## Critério 4

O critério dizia que unir os parágrafos não gera alerta nas citações protegidas. No desenvolvimento sobra um caso em 89: em `xs-0002` há uma aspa esquecida logo antes da citação, e, com tudo num parágrafo só, a leitura das aspas é outra e continua ambígua. O critério passa a ser: **nas citações protegidas, no máximo 2% geram alerta ao unir os parágrafos, e leio cada um.** O resto do critério não muda.

## Resultado do desenvolvimento

| Medida, nos 48 conjuntos já lidos | Antes | Depois |
|---|---|---|
| citações entre parágrafos protegidas inteiras | 0 de 100 | 89 de 100 |
| nelas, palavra apagada apontada como mudança de citação | 1 de 100 | 91 de 100 |
| aspas esquecidas juntadas à fala seguinte | — | 0 de 11 |
| junções certas, entre todas as feitas | — | 94 de 95 |

A junção errada (`lit-0118`) é de um livro do século XIX em que a aspa falta no meio de vinte parágrafos. Nada mais muda nos 4.944 textos.

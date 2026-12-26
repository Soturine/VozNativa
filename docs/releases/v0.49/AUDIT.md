# Auditoria da v0.49

A Skill passa a responder à pessoa em português comum. É o defeito que a [v0.48](../v0.48/AUDIT.md) tentou resolver e não conseguiu.

## O que muda para quem usa

Quem pedia um e-mail recebia o e-mail e uma resposta cheia de `review_required`, "gate", "juiz" e nomes de alerta. A causa era o que o agente lia antes de responder: o JSON do `compare`, com códigos e mensagens em inglês.

- **`compare --plain`** mostra os mesmos alertas em português comum. A primeira linha é o resultado: IGUAL, REPROVADO, CONFERIR ou SEM APONTAMENTO. Depois vêm o que consertar, o que reler, o que ficou de fora a pedido e a frase para terminar a resposta.
- **O trecho mostrado é o que mudou.** Uma frase longa é cortada em volta da palavra onde os dois lados se separam, e a página diz qual é ela.
- **Com ponto em aberto, a resposta leva o trecho à pessoa** ("Ao ler, confira este trecho: …"). Ela não diz mais que nada mudou.
- **A Skill compara também o texto novo** (resumo, e-mail, explicação), que às vezes ela deixava de comparar por não ser "uma edição".

O JSON, os códigos de saída e o motor não mudam.

## Resultado

Plano, critérios e código foram para o repositório antes do sorteio ([PLAN](PLAN.md)). São 144 textos que nenhuma rodada tinha usado, com 20 pedidos inéditos, cada um numa sessão real com a Skill da 0.47 e com a nova.

| | 0.47 | 0.49 |
|---|---|---|
| respostas com status ou código de alerta | 96 de 144 | **1 de 144** |
| respostas com alguma palavra da ferramenta | 94% | **31%** |
| resposta preferida, lida duas vezes às cegas | 21 | **52** (71 empates) |
| textos com erro grave de fato | 4 | 1 |
| entregas que o `compare` ainda reprova | 25 | 30 |
| erros plantados que sobram nas correções (112) | 18 | 20 |

## Foram quatro tentativas

Duas na v0.48 e duas aqui, sempre com textos novos.

- As duas primeiras reprovaram no texto entregue, por um caso cada. Depois se viu que o limite era menor do que a variação entre duas rodadas iguais. A v0.49 dobrou a amostra e manteve os limites na mesma proporção.
- A terceira passou em tudo, menos em um critério: duas respostas calaram uma mudança real que o `compare` tinha apontado. A página mostrava só o começo da frase longa, sem a parte que mudou.
- A quarta passou.

Nas quatro, a melhora da resposta foi grande. O que estava em dúvida era se ela custava algo ao texto.

## Limites

- **31% das respostas ainda têm alguma palavra da ferramenta**, quase sempre o nome do comando ou a informação de que o juiz não rodou.
- **As entregas que o `compare` reprova não diminuíram** (30 contra 25, dentro do limite). Com esta amostra, não dá para dizer se são mais ou se é acaso.
- Algumas respostas comparam e ainda escrevem "não comparei com o original pelo programa". Erram para o lado cauteloso, mas se contradizem.
- **Dois pedidos comuns muitas vezes não acionam a Skill**: "Resume, por favor. Tenho um minuto para ler." (6 de 7 sessões sem ela, na primeira conferência) e "Revisão rápida aqui: só o que estiver errado." (4 de 7). Na 0.47 é igual. Fica para a v0.50.
- A preferência e os erros foram apontados por modelo. Quem rotulou os erros e leu as respostas foi quem escreveu a mudança; os erros, sem saber de que lado eram.
- Um único modelo conduziu as sessões, sobre notícias, ensaios e estudos.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

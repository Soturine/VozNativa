# Auditoria da v0.53

Quem pede um resumo e recebe um nome errado agora vê o nome. Antes, a lista de falhas mostrava o que o resumo tinha deixado de fora.

## O que muda para quem usa

Com corte pedido (`compare --shorten-request`):

- **um nome que a notícia explica não reprova mais o texto pelos cortes.** "STF" para "Supremo Tribunal Federal", o "INFORME" de um cabeçalho ou o "[Nome]" de uma assinatura desligavam a exceção, e todo corte pedido virava falha;
- **um nome sem explicação é a falha.** "Conass" → "Conasems" reprova, e a mensagem diz "Conasems";
- **um nome explicado no lugar de outro** mantém como falha o nome que saiu.

Sem pedido de corte, nada muda.

## Resultado

A primeira tentativa não passou: 3 de 97 nomes trocados por um modelo escapavam, e o limite era 2. A regra ficou mais estrita e foi conferida com notícias novas e os mesmos limites ([PLAN](PLAN.md)). São 190 notícias que nenhuma rodada tinha usado, com um resumo e um e-mail de cada uma, escritos em sessões reais pela Skill da 0.52.

| | 0.52 | 0.53 |
|---|---|---|
| textos entregues reprovados (370) | 67 | **59** |
| nome trocado por um modelo: a falha diz qual é o nome (120) | 2 | **103** |
| nome trocado por um modelo: alguma falha nova (120) | 107 | 106 |
| nome trocado por um inventado, em todo o texto: a falha diz qual é (1.072) | 17 | **1.052** |
| tempo do `compare` | 17,0 s | 16,2 s |

Li os oito textos liberados. Em nenhum há nome ou número errado.

## Limites

- **Uma troca entre nomes da própria notícia pode passar como pergunta**: "Departamento do Tesouro" → "Departamento de Estado", numa notícia que também cita um "secretário de Estado". Foram 2 de 107, exatamente o limite.
- **Um placar trocado** ("3x1" → "3x2") às vezes reprovava por sorte, junto com os cortes. Agora é só pergunta.
- **Boa parte dos 59 textos ainda reprovados parece alarme falso** por um "não", "deve" ou "pode" contado a mais ou a menos. É o próximo alvo.
- São só notícias, um único modelo escreveu as sessões e as trocas, e quem leu os textos foi quem escreveu a regra.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

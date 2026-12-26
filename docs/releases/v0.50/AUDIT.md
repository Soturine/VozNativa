# Auditoria da v0.50

Quem pede com pressa, pede pouco ou faz uma pergunta passa a receber a Skill mais vezes.

## O que muda para quem usa

"Corta pela metade.", "Não entendi este texto. O que ele quer dizer?" e "Tira só os erros de digitação." muitas vezes eram atendidos direto, sem a Skill e sem comparar o resultado com o original. O agente decide pela **descrição** da Skill, e é só ela que muda: diz o que a pessoa pede (resumir em uma frase ou em tópicos, dizer do que trata, ajudar a entender, apontar erros), diz que o pedido simples ou urgente também é dela e diz para que ela não serve (achar um dado, traduzir, converter arquivo).

O motor, os comandos e o resto da Skill não mudam.

## Resultado

Plano, critérios e pedidos foram para o repositório antes do sorteio ([PLAN](PLAN.md)). Os textos são notícias que nenhuma rodada tinha usado.

| Skill acionada em | 0.49 | 0.50 |
|---|---|---|
| pedidos com pressa, pequenos ou em forma de pergunta | 104 de 128 | **117 de 128** |
| pedidos comuns | 48 de 48 | 48 de 48 |
| pedidos que não são dela | 0 de 40 | 0 de 40 |

| texto entregue (64 por versão) | 0.49 | 0.50 |
|---|---|---|
| reprovado pelo `compare` | 13 | 13 |
| com erro grave de fato | 3 | 3 |
| mediana da sessão | 30 s | 31 s |

**Nesta conferência, o texto entregue não melhorou: empatou.** Na primeira, com outros 64 textos, as reprovações tinham caído de 27 para 15. A diferença é que lá a Skill antiga já ficava de fora em 25 sessões, e aqui em 14. Somando as duas conferências e as duas versões, o `compare` reprova 27 de 52 textos feitos sem a Skill e 41 de 204 feitos com ela. A comparação não é sorteada: os pedidos que dispensam a Skill podem ser também os mais difíceis.

## Foram duas tentativas

A primeira reprovou: dois dos 16 pedidos ficaram abaixo da metade, embora o total passasse. Das oito redações medidas, ficou a que mais aciona. Na segunda, o disco encheu no meio, e parte das sessões foi refeita por uma regra que não olha o resultado; o [PLAN](PLAN.md#resultado-da-segunda-tentativa-500de26-passou) conta o que aconteceu.

## Limites

- **Dois resultados passaram no limite exato**: "Tira só os erros de digitação." aciona em 4 de 8 sessões, e as reprovações empataram.
- "Tem erro aqui? Se tiver, arruma." acionou em 5 de 8 com a nova e em 6 de 8 com a antiga.
- No desenvolvimento, a nova acionou em 5 de 64 sessões com perguntas soltas ("Em que ano isto aconteceu?"). Na conferência, em nenhuma de 40. Quando acontece, custa tempo, não erro.
- **Um defeito sério apareceu e não é desta rodada**: numa correção, "vai de encontro ao entendimento" (contraria) virou "vai ao encontro do entendimento" (concorda), e o `compare` não avisou. É o primeiro item da v0.51.
- Um único agente e um único modelo (`haiku`) decidiram, sem outras skills instaladas disputando o pedido.
- Quem rotulou os erros de fato foi quem escreveu a mudança, sem saber de que lado eram.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

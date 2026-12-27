# Plano da v0.54: um "não" contado a mais nem sempre muda o sentido

Aberta em 27/12/2026, logo depois da v0.53, por ordem permanente do mantenedor. Este plano foi gravado antes do sorteio da conferência.

## O defeito

O `compare` conta os "não", "deve" e "pode" do original e do texto entregue. Com corte pedido, a conta quase nunca fecha, e a [v0.51](../v0.51/PLAN.md) já tratava como pergunta a palavra que saiu junto com a sua frase. Mesmo assim, em 1.590 textos encurtados das conferências da v0.47 à v0.53, 270 reprovam, e 99 deles só por essa contagem.

## A regra

Só com corte pedido (`--shorten-request`):

1. **O que o original traz entre aspas também conta como dito.** "A obra 'não atrasou'" explica "a obra não atrasou". Antes, a palavra dentro da citação não era lida, e o "não" do resumo parecia novo.
2. **O aviso sobre o próprio texto não é um fato da notícia.** "O texto não informa o preço" não soma um "não". Só o "não" do aviso é descontado: "a ponte não abriu, e o texto não informa o preço" continua reprovando. E se o original fala de um texto ("o texto do acordo cita o prazo"), o desconto não vale.
3. **"Não só", "mais do que nunca", "como se não bastasse" e "sem esquecer" não negam nada.** Podem sair sem falha. A outra metade da correção: "a neve não só chegou" → "a neve não chegou" agora reprova, e antes passava.

## O que foi medido e recusado

| Hipótese | Textos liberados, dos 99 | Erros verdadeiros que deixam de ser pegos | Decisão |
|---|---|---|---|
| a notícia diz duas vezes e o resumo uma | 3 | 9 de 4.844 | recusada |
| exigir a palavra logo depois do "não" para achar que a frase ficou | 12 | 36 de 4.844 | recusada |
| outra frase da notícia explica melhor o trecho do resumo | 1 | 3 de 1.301 | recusada: quase não ajuda |
| a mesma obrigação dita com outra palavra ("determinou", "podendo") | 2 | 0 de 1.301 | recusada: uma lista nova para dois textos |
| causa inventada como falha (N16), só com conectivo forte | — | pega 40 de 86, mas reprova 28 resumos reais | recusada: li os 28, e quase todos estão certos |

## Desenvolvimento

1.590 textos já usados em outras conferências:

| | 0.53 | nova |
|---|---|---|
| textos reprovados | 270 | 242 |
| reprovado só na nova | — | 0 |
| "não" posto que reprova (2.516) | 2.229 | 2.227 |
| "não" tirado que reprova (723) | 503 | 502 |
| "talvez" posto que reprova (1.994) | 1.314 | 1.311 |
| "pode" e "deve" trocados ou tirados que reprovam (830) | 557 | 557 |
| sentido virado por um modelo que reprova (314) | 169 | 169 |

**O que pesa contra.** O ganho é pequeno e desigual: 35 → 23 nos textos da v0.51 e 59 → 58 nos da última conferência. A maior parte dos textos que ainda reprovam tem data, nome ou número novo, e ali a falha costuma ter razão de ser.

## Conferência

Depois deste commit, `v054_counted_words.py draw` sorteia 250 textos que nenhuma sessão usou, **de quatro gêneros**: 130 notícias (das 480 coletadas para esta rodada), 40 trechos de artigo científico, 40 de ensaio e 40 de discurso na Câmara. Até aqui, a regra de corte pedido só tinha sido medida em notícia. Uma sessão real da Skill publicada (`0.53.0rc1`) escreve um resumo e uma mensagem de cada um, com oito pedidos novos. Um modelo vira o sentido de uma afirmação em 150 dos textos (`v051_moved_words.py natural`). `v054_counted_words.py report` lê os critérios.

### Critérios

1. Pelo menos **5** textos liberados. Nos textos de desenvolvimento foi 1,8% do total; menos do que isso não justifica a mudança.
2. Texto reprovado só na nova: **nenhum**, a não ser que eu leia nele um "não só" virado em "não".
3. Alterações que a 0.53 acusa e a nova não: no máximo **0,5%** das plantadas e **1** das feitas pelo modelo.
4. Sem pedido de corte, os relatórios são **iguais**.
5. Leio cada texto liberado: **nenhum** esconde um "não", "deve" ou "pode" posto, tirado ou trocado.
6. Tempo: no máximo **15%** mais lento, pelo melhor de cinco rodadas alternadas.

O resultado sai também por gênero, sem limite próprio: com 80 textos cada, os outros três gêneros mostram um problema grande, não um pequeno.

Se um critério falhar, a regra sai ou tem uma segunda tentativa, com textos novos.

## Resultado (`c65a6ba`): passou

250 textos, 500 sessões, todas com texto; 493 ficaram mais curtos que o original e entram na conta. Evidência em `v054-conf`.

| critério | limite | resultado | |
|---|---|---|---|
| 1. textos liberados | 5 ou mais | 8 (83 → 75 reprovados) | passou |
| 2. reprovado só na nova | 0 | 0 | passou |
| 3. alteração plantada que escapa | 0,5% | 0 das 1.480 que a 0.53 aponta | passou |
| 3. sentido virado pelo modelo que escapa | 1 | 0 das 62 que a 0.53 aponta | passou |
| 4. sem pedido de corte | iguais | iguais | passou |
| 5. texto liberado que esconde "não", "deve" ou "pode" trocado | 0 | 0 de 8 | passou |
| 6. tempo, melhor de cinco | +15% | 10,58 s → 10,37 s | passou |

Por gênero, os reprovados foram: notícia 46 → 39 de 255; ciência 8 → 8 de 80; ensaio 24 → 23 de 79; discurso 5 → 5 de 79.

**A primeira leitura não valeu.** O relatório usava os mesmos processos para as duas versões, e cada um guardava a primeira que importou: comparou a 0.53 com ela mesma e não achou diferença nenhuma. Corrigi o programa e li de novo os mesmos textos, sem mexer na regra nem nos limites. A leitura inválida ficou guardada na evidência.

## O que isso não prova

- Um só modelo escreve as sessões e outro vira o sentido; quem lê os textos liberados é quem escreveu a regra.
- Os textos são novos para a regra, mas escolhidos pelo próprio projeto. Não é um holdout independente (H2).

# Plano da v0.47: um corte pedido não é uma falha, segunda vez

Aberta em 26/12/2026, logo depois da v0.46, por ordem permanente do mantenedor. É o mesmo defeito: a pessoa pede um resumo ou um e-mail curto, recebe um texto certo, e o `compare` o reprova. A [v0.46](../v0.46/AUDIT.md) levou as falhas de 714 para 113 sem perder nenhuma das 619 alterações plantadas, mas reprovou por um texto num critério e por três em outro.

## A regra

É a da v0.46 (`ceb72d5`):

- **Valor que está numa citação da fonte** é pergunta, não falha, se alguma palavra ou número vizinho veio junto.
- **O mesmo em outra forma** também: sigla de um nome da fonte, sigla de estado, país dito pelo gentílico, grafia sem letra dobrada, "1ª" por "primeira". "1º de janeiro" e "1 de janeiro", "24/04" e "24 de abril" são a mesma data.
- **Lacuna entre colchetes** ("[Cargo]") é pergunta: a pessoa ainda tem de preencher.
- **Com corte pedido, um valor novo mantém como falha só os cortes do mesmo tipo**, os que ele pode ter substituído. Nome sem rastro na fonte mantém todos.

## O que muda em relação à v0.46

Uma linha. **Número por extenso** que retoma alguém ("os dois", no sentido de "ambos") volta a ser tratado como antes da v0.46. Foi a causa dos três textos reprovados só na nova.

## Desenvolvimento

Todos os 381 textos encurtados da v0.46, das duas conferências inclusive:

| | antiga | nova |
|---|---|---|
| textos reprovados, com pedido (381) | 150 | 113 |
| falhas no total | 1.650 | 557 |
| reprovado só na nova | — | 0 |
| alterações plantadas que escapam (1.541) | — | 0 |
| sem pedido (881 textos, 3.180 alterações) | 544 | 544, nenhuma perdida |

Li os valores que viraram pergunta por estar numa citação: todos dizem o mesmo que ela.

## Conferência

**Textos novos, escritos pela Skill publicada.** Os que existiam acabaram. Depois deste commit, `scripts/experiments/v042_skill_real_text.py` sorteia 160 notícias que nenhuma rodada usou (contadas antes: 211 servem para e-mail e 202 para resumo, em parte as mesmas) e roda uma sessão real da Skill da `0.45.0rc1` em cada uma, com oito pedidos inéditos: 80 e-mails ou recados e 80 resumos. O `compare` das duas versões lê os textos entregues que ficaram mais curtos que a notícia. Sessão que não entrega texto fica de fora e é contada.

### Critérios

Os limites são os da v0.46.

1. Textos reprovados com corte pedido: no máximo **80%** da antiga, e falhas no total no máximo **dois terços**. Se a antiga reprovar menos de 20 textos, não há o que provar, e reprova.
2. Texto reprovado só na nova: **nenhum**.
3. Alteração plantada que a antiga reprova e a nova não, ou em que a troca (o valor que entrou ou o que saiu) deixa de ser falha: **nenhuma**.
4. Sem pedido de corte: **nenhum** texto muda de reprovado para outra coisa, e **nenhuma** alteração plantada se perde.
5. Leio cada texto que deixou de ser reprovado e cada valor ou nome que virou pergunta. Os que não dizem o mesmo que a fonte: no máximo **10%**. Valor errado que deixou de ser falha por outro motivo: **nenhum**.
6. Tempo: no máximo **15%** mais lento, pelo melhor de cinco rodadas alternadas.

Se um critério falhar, a mudança sai ou tem uma segunda tentativa, com textos novos.

## O que isso não prova

- Que o texto encurtado é bom. O `compare` só diz o que conferir.
- Que não há mais falha falsa em texto encurtado. Sobram as de causa, de negação e de modo ("deve", "pode"), que esta versão não toca. Parte delas é mudança de verdade.
- As alterações plantadas são simples. Um valor certo ligado ao fato errado, com palavras vizinhas parecidas, vira pergunta, não falha.
- São só notícias, e as sessões usam um único modelo.
- Quem lê os valores é quem escreveu a regra.

## Primeira tentativa (`70791f2`): reprovou no critério 3

As 160 sessões entregaram texto; 146 ficaram mais curtas que a notícia.

| critério | antiga | nova | limite | |
|---|---|---|---|---|
| 1. textos reprovados (146) | 62 | 37 | ≤ 49 | passou |
| 1. falhas no total | 458 | 68 | ≤ 305 | passou |
| 2. reprovado só na nova | — | 0 | 0 | passou |
| 3. alteração plantada que escapa (565) | — | 2 | 0 | **reprovou** |
| 4. sem pedido de corte (160 textos, 620 alterações) | 144 | 144, nenhuma perdida | iguais | passou |
| 6. tempo, melhor de cinco | 1,05 s | 1,03 s | ≤ 15% a mais | passou |

O critério 5, de leitura, não foi fechado, porque a tentativa já tinha reprovado.

As duas que escaparam:

- **"9 milhões" → "10 milhões"** passava por arredondamento, numa regra da v0.11. Mas 9 e 10 têm a mesma precisão. A versão antiga errava igual; o texto reprovava por outro motivo.
- **"2 milhões chegaram" → "3 milhões chegaram"**, numa fonte que também diz "3 milhões de doses".

## Segunda e última tentativa

As 160 sessões passaram a ser de desenvolvimento. Mudou:

- **Valor de um só algarismo não se arredonda.** "9" não vira "10".
- **Valor no lugar de outro.** Ao lado de algo novo no texto, se as palavras em volta de um valor são as de outro valor da fonte, que sumiu, o que sumiu continua como falha.

| desenvolvimento, com pedido (527 textos) | antiga | nova |
|---|---|---|
| textos reprovados | 212 | 151 |
| falhas no total | 2.108 | 629 |
| reprovado só na nova | — | 0 |
| alterações plantadas que escapam (2.106) | — | 0 |

**Amostra nova:** outras 160 notícias que nenhuma rodada usou, 80 e-mails ou recados e 80 resumos, com oito pedidos inéditos, uma sessão da Skill da `0.45.0rc1` em cada. Saem da metade "dev" do acervo, porque da outra sobram poucas (a divisão serve para não repetir texto, e estes nunca foram usados): há 928 para resumo e 958 para e-mail.

**Os critérios e os limites são os mesmos.** Se reprovar, a mudança sai, e a v0.47 fecha sem versão.

### Resultado da segunda tentativa (`c467763`): passou

As 160 sessões entregaram texto; 159 ficaram mais curtas que a notícia.

| critério | antiga | nova | limite | |
|---|---|---|---|---|
| 1. textos reprovados (159) | 61 | **42** | ≤ 48 | passou |
| 1. falhas no total | 608 | **212** | ≤ 405 | passou |
| 2. reprovado só na nova | — | 0 | 0 | passou |
| 3. alteração plantada que escapa (627) | — | 0 | 0 | passou |
| 4. sem pedido de corte (160 textos, 641 alterações) | 148 | 148, nenhuma perdida | iguais | passou |
| 5. valores e nomes que não dizem o mesmo que a fonte (49 lidos) | — | 0 | ≤ 10% | passou |
| 5. valor errado nos 19 textos que deixaram de ser reprovados | — | 0 | 0 | passou |
| 6. tempo, melhor de cinco | 1,06 s | 1,08 s | ≤ 15% a mais | passou |

Dos 49, 20 são valores tirados de citação, 8 são siglas e 21 são lacunas a preencher.

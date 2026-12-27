# Plano da v0.53: um nome novo não faz de todo corte uma falha

Aberta em 27/12/2026, logo depois da v0.52, por ordem permanente do mantenedor.

## O defeito

Na conferência da v0.52, 44 de 243 resumos e e-mails reprovaram, e em 25 a falha era um nome, um número ou uma citação que o resumo **deixou de fora**. A pessoa tinha pedido o corte, e a [v0.47](../v0.47/PLAN.md) já tratava isso como pergunta.

A exceção se desligava inteira quando o texto trazia um nome que a notícia não tem. Bastava "STF" para "a ministra do Supremo Tribunal Federal Rosa Weber", "Amazônia" para "amazônica" ou o "AVISO" de um cabeçalho. Em 1.719 textos entregues, 217 reprovavam por omissão, e em 89 deles a única novidade era um nome.

A lista vinha errada também quando o nome era inventado: acusava os cortes, e o nome aparecia só como pergunta.

A fila apontava antes para alegação que vira fato (N15). Procurei esse erro nos mesmos 1.719 textos e achei um caso claro. Fica para depois.

## A regra

Só com corte pedido (`--shorten-request`):

- **nome que a notícia explica** não muda nada nos cortes: sigla de nomes dela ("STF", "ABIN"), estado por extenso ou abreviado, outra forma de uma palavra que ela tem ("Senado", de "os senadores"), cabeçalho ou assinatura;
- **nome sem explicação** reprova o texto, e a falha diz qual é o nome;
- **nome explicado no lugar de outro** ("aprovado na Câmara" → "aprovado no Senado", numa notícia que também cita um senador): o nome que saiu continua como falha;
- número novo e citação nova seguem como antes.

Três testes antigos exigiam que os cortes fossem a falha. Agora exigem que o nome seja, e os textos continuam reprovados.

## Desenvolvimento

1.719 textos encurtados das conferências anteriores:

| | 0.52 | nova |
|---|---|---|
| textos reprovados | 377 | 336 |
| reprovado só na nova | — | 0 |
| nome trocado por outro inventado (5.491 acusados pela 0.52) | — | escapam 0 |
| nome trocado por um modelo (78 acusados) | — | escapam 0 |
| número trocado (2.048 acusados) | — | escapam 7 |

Li os nomes e os cortes dos 41 textos liberados, e em nenhum o nome novo é errado.

**O que pesa contra.** Metade do ganho nas duas últimas conferências vem de um pedido só, o aviso para a associação de moradores, por causa dos cabeçalhos. E um placar trocado ("3x1" → "3x2") às vezes reprovava por sorte, junto com os cortes; agora é só pergunta.

## Conferência

Depois deste commit, `v051_moved_words.py draw --asked-again` sorteia 160 notícias que nenhuma rodada usou (contadas antes: 357 livres), com **oito pedidos novos**, dois deles de comunicado ou mural. Uma sessão real da Skill publicada (`0.52.0rc1`) escreve um resumo e um e-mail de cada uma. Um modelo troca um nome em 120 dos textos. `v053_new_names.py`, já testado nos textos da conferência anterior, lê os critérios.

### Critérios

1. Textos reprovados: no máximo **95%** da 0.52. Se ela reprovar menos de 30, não há o que provar, e a mudança não passa.
2. Texto reprovado só na nova: **nenhum**.
3. Alterações que a 0.52 acusa e a nova não: no máximo **2** dos nomes trocados pelo modelo, **0,5%** dos nomes inventados e **2,5%** dos números.
4. Sem pedido de corte, os relatórios são **iguais**.
5. Leio cada texto liberado: **nenhum** esconde nome ou número errado que a 0.52 apontava.
6. Tempo: no máximo **15%** mais lento, pelo melhor de cinco rodadas alternadas.

Se um critério falhar, a regra sai ou tem uma segunda tentativa, com textos novos.

## Resultado da primeira tentativa (`35476d5`): não passou

160 notícias, 320 sessões, 312 textos mais curtos que a notícia. Evidência em `v053-conf`.

| critério | limite | resultado | |
|---|---|---|---|
| 1. textos reprovados | 95% | 54 → 50 (92,6%) | passa |
| 2. reprovado só na nova | 0 | 0 | passa |
| 3. nome trocado pelo modelo que escapa | 2 | **3 de 97** | **não passa** |
| 3. nome inventado / número que escapa | 0,5% / 2,5% | 1 de 1.001 / 1 de 384 | passa |
| 4. sem pedido de corte | iguais | iguais | passa |
| 5. texto liberado com nome ou número errado | 0 | 0 de 4 | passa |
| 6. tempo | +15% | −0,5% | passa |

Nos três casos a regra aceitou como explicação uma semelhança casual:

- "Conass" virou "Conasems", outro órgão: as cinco primeiras letras são iguais;
- "(PL-RJ)" virou "(PL-SP)": "SP" foi lido como as iniciais de dois nomes seguidos no texto;
- "governo federal" virou "Ministério Público Federal": "Público" começa como "Pública", de "Segurança Pública". Aqui a 0.52 não apontava o nome trocado, só cortes que não tinham relação com ele.

## Segunda tentativa

A explicação ficou mais estrita. Uma palavra comum da notícia continua explicando um nome ("Senado", de "os senadores"), mas só se estiver escrita em minúsculas nela. Além disso:

- um **nome** da notícia só explica outro que o contém inteiro ("COP", de "COP30"), e não um que começa parecido;
- a sigla precisa de três letras ou mais, tiradas das palavras de **um mesmo nome**, e a sigla de um estado nunca é lida letra por letra.

Nas três trocas acima, a falha agora é o nome posto: "Conasems", "SP" e "Público".

Nos textos da primeira tentativa, agora de desenvolvimento, as trocas do modelo que escapam vão de 3 para 0 de 97, e a contagem de reprovados é a mesma (54 → 50). Nos 1.719 textos anteriores, 377 → 337 (era 336), 0 de 5.491 trocas de nome e 7 de 2.048 números escapam.

**Conferência.** Depois deste commit, `v051_moved_words.py draw --asked-again --split both` sorteia 190 das 197 notícias de tamanho usado que restam, com os mesmos oito pedidos: 380 sessões da `0.52.0rc1`. Um modelo troca um nome em 120 dos textos. **Os seis critérios e os limites são os mesmos.** É a última tentativa da rodada: se um falhar, a regra sai.

## Resultado da segunda tentativa (`b21c0f5`): passou

190 notícias, 380 sessões, todas com texto; 370 ficaram mais curtos que a notícia. Evidência em `v053-conf2`.

| critério | limite | resultado | |
|---|---|---|---|
| 1. textos reprovados | 95% | 67 → 59 (88%) | passou |
| 2. reprovado só na nova | 0 | 0 | passou |
| 3. nome trocado pelo modelo que escapa | 2 | 2 de 107 | passou, no limite |
| 3. nome inventado / número que escapa | 0,5% / 2,5% | 0 de 1.188 / 0 de 477 | passou |
| 4. sem pedido de corte | iguais | iguais | passou |
| 5. texto liberado com nome ou número errado | 0 | 0 de 8 | passou |
| 6. tempo, melhor de cinco | +15% | 17,0 s → 16,2 s | passou |

As duas trocas que escapam foram feitas com palavras da própria notícia: "Departamento do Tesouro" → "Departamento de Estado", e "Curitiba" → "São Paulo". A 0.52 acusava nelas que "Tesouro" e "Curitiba" tinham saído.

## O que isso não prova

- São notícias, e um só modelo escreveu as sessões e as trocas.
- Uma correção de nome ("Fenando" → "Fernando") continua reprovando quando há cortes. Trocar a grafia de um nome próprio pede leitura.

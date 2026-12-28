# Plano da v0.72: a palavrinha que não serve ao verbo ou ao nome do lado

Aberta em 27/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O defeito

Das 127 frases com descuidos do dia a dia que escrevi para a [v0.70](../v0.70/PLAN.md), o programa ainda se cala em 73. Boa parte é questão de gosto ou de registro ("vou no banco", "vi ele na feira"). Procurei as outras em 270 mil trechos já lidos e fiquei com as que têm resposta certa na própria frase:

| Tipo | Exemplo | Sugestão |
|---|---|---|
| `time_where` | "há casos onde a regra falha", "uma época onde" | em que |
| `it_was_me` | "não foi eu que abri" | fui |
| `missing_de` | "as músicas que você gosta" | de que |
| `half_adverb` | "a sala ficou meia escura" | meio |
| `written_apart`, já existente | "gente mal educada", "um mal entendido", "campanha mal sucedida" | mal-educada, mal-entendido, malsucedida |
| `verb_government`, já existente | "prefiro o chá do que o café" | ao: o aviso já existia, mas sem dizer a forma |

O aviso de "preferir" também acusava "prefiro um livro mais curto do que este", que compara dois livros e está certo. Agora cala.

Tudo entra como **sugestão**. Em texto informal os quatro tipos novos não contam como erro: são comuns na fala. Perto de grafia antiga, "meia" e "onde" se calam, porque os livros antigos escreviam assim.

## Desenvolvimento

As regras foram escritas sobre trechos já lidos. Li ali os 171 achados dos quatro tipos novos, 70 de "mal" e 60 de "preferir". Os falsos vinham de poucas causas, já corrigidas: "e era onde moravam", em que "era" é verbo; "aos cinco anos, onde foi criado", sem a vírgula; "as pessoas que gostam", que são quem gosta; "neste momento onde eu moro".

Nas 355 formas aplicadas, o `compare` só reprovou as que estavam dentro de aspas.

## Conferência

Depois deste commit, `v072_usage.py collect --split conf` colhe parágrafos em um terço das páginas (número divisível por três) de seis arquivos de artigos e dos dois de conversa da Wikipédia de 01/12/2026. As próprias regras escolhem os parágrafos, mais um em cada 300 ao acaso. Fica de fora toda página de que alguma rodada guardou trecho.

Leio até **50** achados de cada tipo e fonte, um por página, e no máximo três da mesma forma. De `written_apart` e `verb_government`, só o que a v0.71 não dizia.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`).
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos, e a página das regras diz que a medida é pequena. Tipo sem nenhum achado: sai.
3. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação, em pelo menos 1.000 formas (`--split forms`, que ninguém lê).
4. Achado da versão anterior que some sem outro no lugar: só os de "preferir" que comparavam duas coisas.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.71, na mediana de seis medidas, três em cada ordem.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

## Resultado da primeira tentativa: três passaram, três reprovaram

Colhi 522 parágrafos, depois de tirar as páginas de rodadas anteriores. Antes de ler, vi um defeito no sorteio: o limite de três achados "da mesma forma" olhava só a palavra marcada, que em "casos onde" é sempre "onde", e deixava ler 3 achados de 273. Passei a contar o nome junto ("casos onde", "época onde"), e nos tipos raros leio todos. O conserto só aumentou a leitura. Li 139 achados, e caso duvidoso contou como errado.

| Tipo | Errados | | |
|---|---|---|---|
| `written_apart`, só "mal …" | 1 de 48 | 2% | passou |
| `it_was_me` | 0 de 9 | — | passou; medida pequena |
| `half_adverb` | 0 de 1 | — | passou; medida muito pequena |
| `time_where` | 6 de 56 | 10,7% | reprovou |
| `missing_de` | 4 de 23 | 17% | reprovou |
| `verb_government`, a forma oferecida | 1 de 2 | — | reprovou |

Nenhum achado da v0.71 sumiu. As causas dos erros:

- "onde" que se refere a um lugar dito antes: "viveu nos Países Baixos mais de uma década onde foi professora", "o lugar ou situação onde vale tudo". Agora cala.
- "esperamos que você goste", em que "que" liga duas orações, e nome de disco entre aspas. Agora cala.
- "uma coisa que eu gostei e respeitei": só um dos dois verbos pede "de". O aviso fica, sem oferecer forma.
- "prefere ir ao jogo do que a casa da namorada": a forma oferecida ficava pior. O aviso fica, sem forma.

Em 269 mil parágrafos já lidos, os consertos não calaram nenhum achado.

## Segunda tentativa

Congelada neste commit, antes de colher. `--split second` usa outro terço das páginas dos mesmos arquivos, com as mesmas exclusões e mais as da primeira tentativa. Os critérios são os mesmos, e caso duvidoso conta como errado. Leio os três tipos que reprovaram, do mesmo jeito, e também `it_was_me` e `half_adverb`, que tinham poucos casos: neles vale a soma das duas leituras. O tipo que reprovar de novo sai.

## Resultado da segunda tentativa: os dois tipos passaram, a forma de "preferir" saiu

Textos novos, 149 achados sorteados. Li os 101 dos tipos em julgamento; caso duvidoso contou como errado.

| Tipo | Errados | | |
|---|---|---|---|
| `time_where` | 5 de 58 | 8,6% | passou |
| `missing_de` | 1 de 23 | 4% | passou |
| `it_was_me` | 0 de 17; com a primeira, 0 de 26 | 0% | passou |
| `half_adverb` | nenhum achado; com a primeira, 0 de 1 | — | fica, com medida muito pequena |
| `verb_government`, a forma oferecida | 1 de 3 | — | reprovou de novo: **saiu** |

Os erros de `time_where` são quase todos nomes: "a telenovela *Amar otra vez* onde", "a série *Um Dia* onde".

Em "prefere submeter-se aos bizantinos do que a Zengui", o programa oferecia "à", mas Zengui é um homem. O aviso de "preferir… do que" continua como era na v0.71, sem forma. Fica só o conserto que cala quando se comparam duas coisas.

## Formas oferecidas: passou

Nos parágrafos de `--split forms` havia só 516 formas, menos que as 1.000 do critério 3: quase todas as páginas já tinham sido usadas. Juntei as formas das duas conferências. O `compare` não mudou por causa delas até ali. Das **1.510** formas, ele reprovou 57, **todas dentro de citação**.

Ele também pedia revisão em 50 trocas de "mal sucedida" por "malsucedida", como se uma palavra tivesse sumido. Agora lê as duas como a mesma.

Ao testar isso apareceu um buraco antigo: "foi mal recebida" virava "foi bem recebida" sem aviso. É assunto da v0.73.

## Qualificação

| critério | limite | resultado |
|---|---|---|
| 1. achados errados, por tipo | 10% | `time_where` 8,6%, `missing_de` 4%, "mal …" 2%, `it_was_me` 0% |
| 2. tipo com menos de dez achados | todos certos | `half_adverb`: 1 de 1, medida muito pequena |
| 3. forma oferecida que faz o `compare` reprovar, fora de citação | zero | zero, em 1.510 |
| 4. achado da versão anterior que some | só os de "preferir" que comparam | só eles |
| 5. tempo do `diagnose` | +5% | 0,6% e 1,3% a mais, em duas medidas |
| 6. suíte inteira; nada corrigido sozinho | — | passa |

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Wikipédia não é redação de escola nem e-mail de trabalho.

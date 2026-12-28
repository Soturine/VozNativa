# Plano da v0.75: "sua mensagens", "embora ele é", "bastante pessoas"

Aberta em 28/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O defeito

Continuação das 112 frases da [v0.74](../v0.74/PLAN.md). Contei as que ainda passavam em 573 mil trechos já lidos e fiquei com as que têm resposta certa na própria frase:

| Tipo | Exemplo | Sugestão |
|---|---|---|
| `owner_number` | "li sua mensagens" | suas |
| `subjunctive` | "embora ele é novo", "talvez ela vai", "caso existe" | seja, vá, exista |
| `bastante_plural` | "vieram bastante pessoas" | bastantes |
| `thousand_gender` | "as milhares de cartas" | os |
| `ha_time`, já existente | "estou aqui a quatro anos" | há |
| `misspelling`, já existente | "juíz", "ítens", "infelismente", "simplismente", "infrigir" | juiz, itens, infelizmente… (91 formas novas) |
| `connective`, já existente | "é uma perca de tempo" | perda |

O programa não avisa em "não acho que está certo" nem em "isso sugere que é tarde": ali o indicativo é aceito. Também cala quando o verbo no plural pediria dois consertos ("embora os cavalos pode"): avisa, sem oferecer forma.

Tudo entra como **sugestão**; nada passa a ser corrigido sozinho.

O `compare` perguntava se o tempo do verbo tinha mudado quando "embora ele é" virava "embora ele seja". Agora aceita essa troca, e só ela.

## Desenvolvimento

Li, nos trechos já lidos, todos os achados de quatro dos cinco primeiros tipos (cerca de 300) e 130 dos 304 de `owner_number`. Os falsos vinham de poucas causas, já corrigidas: "para que é que serve", "a data precisa", "embora há poucas horas", "um desejo que pode", "limita o trabalho extra a 360 horas". Das 653 formas aplicadas, o `compare` só reprovou as de dentro de aspas e perguntou em 4.

## Conferência

Depois deste commit, `v075_concord.py collect --split conf` colhe parágrafos em um terço das páginas (número divisível por três) de seis arquivos de artigos e dos dois de conversa da Wikipédia de 01/12/2026. As próprias regras escolhem os parágrafos, mais um em cada 300 ao acaso. Fica de fora toda página de que alguma rodada guardou trecho, a v0.74 inclusive.

Leio até **50** achados de cada tipo e fonte, um por página; de palavra escrita errada, no máximo três da mesma. Dos tipos que já existiam, só o que a v0.74 não dizia.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`). Caso duvidoso conta como errado.
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos, e a página das regras diz que a medida é pequena. Tipo sem nenhum achado: sai.
3. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação, em pelo menos 1.000 formas (`--split forms`, que ninguém lê, somado às conferências se faltar).
4. Achado da v0.74 que some sem outro no lugar: **zero**.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.74, na mediana de seis medidas, três em cada ordem. O do `compare`: também 5%.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

## Resultado da primeira tentativa: um tipo reprovou

Colhi 730 parágrafos de páginas que nenhuma rodada tinha usado e li os 275 achados sorteados. Caso duvidoso contou como errado. Nenhum achado da v0.74 sumiu.

| Tipo | Errados | | |
|---|---|---|---|
| `misspelling`, formas novas | 0 de 58 | 0% | passou |
| `owner_number` | 1 de 101 | 1% | passou |
| `thousand_gender` | 1 de 36 | 3% | passou |
| `bastante_plural` | 1 de 12 | 8% | passou; medida pequena |
| `ha_time`, forma nova | 0 de 6 | — | passou; medida pequena |
| `subjunctive` | 7 de 61 | 11,5% | reprovou |
| `connective`, "perca de tempo" | nenhum achado | — | sai, se a segunda também não achar |

As causas dos erros de `subjunctive`: "o grande desejo que ele tem", em que "desejo" é nome; "embora está [esta] rejeite a proposta"; "é dito pouco antes que o número é maior"; "caso o contrário é preferível". E um de `bastante_plural`: "foram bastante críticas da série". O conserto cala sete achados em 1.060, todos falsos.

## Segunda tentativa

Congelada neste commit, antes de colher. `--split second` usa outro terço das páginas dos mesmos arquivos, com as mesmas exclusões e mais as da primeira tentativa. Os critérios são os mesmos. Leio `subjunctive`, que reprovou, e também `bastante_plural`, `ha_time` e "perca de tempo", que tinham poucos casos: neles vale a soma das duas leituras. Se `subjunctive` reprovar de novo, sai.

Depois de congelar, e antes de medir ou ler a segunda coleta, as formas do `--split forms` mostraram outro erro: em "embora São Vicente tenha", o programa oferecia "sejam". Nome de santo agora cala. Os critérios não mudaram.

## Resultado da segunda tentativa: passou

Colhi 1.447 parágrafos de páginas novas e li os 85 achados dos quatro tipos combinados. Nenhum achado da v0.74 sumiu.

| Tipo | Errados na segunda | Nas duas leituras | |
|---|---|---|---|
| `subjunctive` | 3 de 63, ou 5% | vale só a segunda | passou |
| `bastante_plural` | 0 de 13 | 1 de 25, ou 4% | passou |
| `ha_time`, forma nova | 1 de 8 | 1 de 14, ou 7% | passou |
| `connective`, "perca de tempo" | 0 de 1 | 0 de 1 | fica; a medida é de um caso só |

Os erros: "embora há cerca de 14 anos que se tinha ausentado", em que "há" conta o tempo; "só peço que dá próxima vez", de "da"; "talvez não vai caia"; e "está localizada a duas horas ao norte", que é distância. Corrigi as causas depois da leitura, menos a de "vai caia". O conserto cala quatro achados nos três conjuntos, todos falsos.

Das 1.647 formas oferecidas nos três conjuntos, o `compare` não reprova nenhuma fora de citação. Outras duas o programa deixa de oferecer, porque o `compare` as leria como mudança de sentido.

## Qualificação

| critério | limite | resultado |
|---|---|---|
| 1. achados errados, por tipo | 10% | "sua mensagens" 1%, "as milhares" 3%, "bastante" 4%, "embora ele é" 5%, "a quatro anos" 7%, palavras escritas errado 0% |
| 2. tipo com menos de dez achados | todos certos | "perca de tempo", 1 achado, certo |
| 3. forma oferecida que faz o `compare` reprovar, fora de citação | zero | zero, em 1.647 |
| 4. achado da v0.74 que some sem outro no lugar | zero | zero |
| 5. tempo do `diagnose` e do `compare` | +5% | `diagnose` 1,5% a mais, `compare` 0,6% a mais |
| 6. suíte inteira; nada corrigido sozinho | — | passa |

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Wikipédia não é redação de escola nem e-mail de trabalho.

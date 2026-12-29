# Plano da v0.91: os avisos falsos que as versões 0.80 a 0.90 trouxeram para texto publicado

Aberta em 29/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de coletar os textos da conferência.

## O problema

A [v0.79](../v0.79/PLAN.md) mediu 9,1% de avisos falsos em textos inteiros já publicados, com limite de 8%, e não prometeu nada. Depois dela vieram onze versões com regras novas, quase todas para rascunho e conversa. Cada uma foi conferida nos textos a que se destina, e nenhuma refez a conta em texto publicado.

## O que os textos conhecidos mostram

Nos 5.221 textos dos cinco sorteios anteriores, a v0.79 dava 1.923 avisos e a v0.90 dá 2.066. Li todos os 143 que entraram: **20 são falsos (14%)**. As regras novas pioraram a taxa.

| Aviso | Falsos entre os novos | Causa | O que mudou |
|---|---|---|---|
| `accent_in_context` | 6 de 33 | "essa variável especifica a causa", "a segunda evidencia o caráter", "Ai, amor" | antes de artigo, a forma em -a é verbo; "ai" que suspira fica como está |
| `onde_aonde` | 5 de 8 | "chegar aonde as pessoas estão" | olha também o verbo que vem antes |
| `missing_accent` | 4 de 48 | palavra ao lado de inglês ou francês | mais palavras estrangeiras vizinhas |
| `singular_crase` | 2 de 12 | "pode ter relacionado a quantidade" | não pede crase depois de "ter" e "por" |
| `future_subjunctive` | 2 de 2 | "a se erguerem e se fazerem ouvir" | infinitivo coordenado |
| `connective` | 1 de 1 | "em baixo e alto apoio" | nível, não lugar |

Uma causa vale para muitos tipos: **fala transcrita dentro de um artigo ou de uma reportagem** ("tinha fraqueza nas perna"). Em texto de 3.000 letras ou mais que, no todo, não fala na primeira pessoa, os avisos de concordância, regência e colocação calam no trecho em que alguém diz "eu". O custo é conhecido: some também o descuido de quem transcreveu.

Nos textos já lidos saem 25 avisos falsos, 6 certos e 11 sem leitura anterior. Dos 6 certos, todos estão em fala citada ou em carta reproduzida. Nos textos de fórum, para os quais as regras da v0.88 à v0.90 foram feitas, some 1 aviso em 1.308. **Nada disso é medida**, porque as correções foram feitas olhando para esses textos.

## Conferência

Os textos são os do sorteio `sixth` de `scripts/v071_build_published_corpora.py`: até 300 reportagens, 480 notícias e 90 artigos científicos, nenhum repetido dos anteriores. `scripts/experiments/v071_published.py <saída> --sixth` passa o `diagnose` em tudo. Leio todos os avisos, se forem até 600. Se passarem disso, leio 400 sorteados e, além deles, todas as correções automáticas e todos os avisos graves.

Conta-se como nas leituras anteriores: é **falso** o aviso em que o texto está certo como está, ou em que o descuido existe mas a forma oferecida está errada. Grafia de Portugal e grafia de antes de 2009 não contam como falso quando o aviso diz a regra brasileira de hoje. Caso duvidoso conta como falso.

### Critérios

1. No máximo **8%** de avisos falsos, e no máximo **0,4** por 10 mil palavras.
2. Correção automática errada: **zero**.
3. Nenhum tipo com dez avisos ou mais passa de **10%** de falsos.
4. Avisos da v0.90 que somem nesses textos: leio todos, e no máximo **10%** podiam ter ficado. Com menos de dez, no máximo um.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.90.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Se o critério 1, 2 ou 3 reprovar, há **uma** segunda tentativa, com os textos do sorteio `seventh`, depois de corrigidas as causas. Vale o número da segunda, e o da primeira fica escrito ao lado. Se reprovar de novo, os documentos dizem o número medido e a versão não promete nada.

Um tipo que passe de 10% de falsos com dez avisos ou mais vira nota, sem forma oferecida, como na v0.76.

## Resultado da primeira leitura: reprovou num critério

490 textos novos, 828.598 palavras: 300 reportagens, 90 artigos e só 100 notícias, porque **as notícias inéditas dessa fonte acabaram**. O programa deu 362 avisos, e li todos.

| Critério | Limite | Resultado | |
|---|---|---|---|
| 1. avisos falsos | 8%; 0,4 por 10 mil palavras | **6,9%** (25 de 362, intervalo de 95% de 4,7% a 10,0%); 0,30 por 10 mil | passou |
| 2. correção automática errada | zero | zero, em 1 | passou |
| 3. tipo com dez avisos ou mais | 10% de falsos | `plural_agreement` 5 de 21; os outros seis, no máximo 1 de 16 | **reprovou** |
| 4. avisos da v0.90 que somem | no máximo um podia ter ficado | 3 somem: um falso, um em trecho citado, e um que devia ter ficado | passou |
| 5. tempo do `diagnose` | +5% | igual | passou |
| 6. suíte inteira; nada corrigido sozinho | — | passa | passou |

Por grupo: reportagens, 15 falsos em 244; artigos científicos, 10 em 105; notícias, nenhum em 13.

A v0.90 dá 365 avisos nestes mesmos textos, 26 deles falsos (7,1%). **A melhora em relação às leituras da v0.79 vem dos textos sorteados, não das correções**: as causas de um sorteio quase não se repetem no seguinte.

O que mudou depois da leitura:

| Causa | O que o programa faz agora |
|---|---|
| "pela boca de todos corre", "os agride", "e os levado a refletir" | é pronome, não artigo: cala |
| "as due dates", "vários media", "ao calhas", "na polis", "à communitas", "tamil" | cala |
| "foi preciso a interferência" | não pede mais "precisa": a palavra quase não concorda hoje |
| "estavam dormido" | oferece "dormindo", não "dormidos" |
| "isso facilitou para mim aprender" | não pede "para eu" |
| legenda que se repete a cada fórmula | não é frase repetida |
| presente histórico em artigo | só avisa em texto que narra |
| a autora de um artigo conta a própria história | volta a avisar: sem aspas, sem dois-pontos e sem marca de fala, quem diz "eu" é quem escreve |

Com isso, dos 25 falsos ficam 9, e nenhum dos 337 certos some. **Isso não é medida.**

## Segunda leitura

Congelada neste commit, antes de coletar os textos do sorteio `seventh`: 300 reportagens, 90 artigos e as notícias que ainda houver. Leio todos os avisos, com os mesmos seis critérios.

## Resultado da segunda leitura: passou

390 textos novos, 788.364 palavras: 300 reportagens e 90 artigos científicos. Notícia inédita não há mais. O programa deu 344 avisos, e li todos.

| Critério | Limite | Resultado | |
|---|---|---|---|
| 1. avisos falsos | 8%; 0,4 por 10 mil palavras | **6,1%** (21 de 344, intervalo de 95% de 4,0% a 9,2%); 0,27 por 10 mil | passou |
| 2. correção automática errada | zero | zero, em 6 | passou |
| 3. tipo com dez avisos ou mais | 10% de falsos | o pior é `missing_accent`, 6 de 70; `repeated_word` 1 de 12; seis tipos sem nenhum | passou |
| 4. avisos da v0.90 que somem | no máximo um podia ter ficado | 7 somem, e um podia ter ficado ("com essa mídias") | passou |
| 5. tempo do `diagnose` | +5% | igual | passou |
| 6. suíte inteira; nada corrigido sozinho | — | passa | passou |

Por grupo: reportagens, 11 falsos em 247 (4,5%); artigos científicos, 10 em 97 (10,3%).

Nos mesmos textos a v0.90 dá 351 avisos, 27 deles falsos (7,7%). Desta vez parte da melhora vem das correções: 6 falsos saem, e nenhum entra.

**Uma regra de leitura ficou mais dura no caminho.** Nesta leitura contei como falso todo descuido que está na fala transcrita de alguém ("a única renda que nós tinha"). Na primeira, quatro casos assim tinham contado como certos. Com a mesma regra, a primeira leitura daria 29 em 362, ou 8,0%, em vez de 6,9%.

`plural_agreement` errou 3 de 9. Com menos de dez avisos, o critério 3 não se aplica, e o tipo continua como nota, sem forma oferecida.

### O que sobrou

Os 21 falsos têm causas variadas: fala transcrita (5), palavra de outra língua (4), forma errada para um descuido verdadeiro (3) e nove causas que aparecem uma vez cada. Nenhum foi corrigido depois da leitura.

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Textos publicados têm poucos descuidos: a conta não diz quantos avisos falsos saem num rascunho.

# Plano da v0.76: quantos avisos falsos o `diagnose` dá hoje em texto publicado

Aberta em 28/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de baixar os textos da conferência.

## O problema

A v0.71 mediu os avisos falsos em textos inteiros que alguém já tinha revisado: 17% na primeira conferência e 8,4% na segunda, com limite de 8%. A versão saiu sem afirmar que os avisos falsos ficavam abaixo do limite. Depois dela entraram três grupos de regras (v0.72, v0.74 e v0.75), cada um medido sozinho, em parágrafos escolhidos por ter a forma procurada. Falta refazer a conta em textos inteiros.

## O que os textos conhecidos mostram

Rodei o programa de hoje nos 2.402 textos das duas conferências da v0.71. Saíram 802 avisos. Dos 103 falsos de então, no máximo 26 continuam. Entre os 63 avisos novos, 5 eram falsos:

| Aviso | Causa | O que mudou |
|---|---|---|
| `singular_crase` | "adotou como referência a multiplicação", "tomar como apoio a própria língua" | cala: a palavra depois de "como" não pede o "a" |
| `singular_crase` | "pesquisas que referem a latência" | "referir" só pede "a" com "se" |
| `singular_crase` | "caso contrário a candidatura seria proibida" | cala |
| `subjunctive` | "Caso é sem gravidade", título de notícia | sem sujeito e sem vírgula adiante, "caso" é o nome |
| `acronym_redefined`, dos antigos | "Fonds monétaire international (FMI)" | outra língua não é outro sentido da sigla |
| `repeated_sentence`, dos antigos | lista de abreviaturas embaixo de cada tabela; verso repetido | cala |

Nesses textos, os consertos calaram 10 avisos, todos falsos. Isso não é medida: os textos já eram conhecidos.

## Conferência

`scripts/v071_build_published_corpora.py <estrato> third` continua os mesmos sorteios de onde a segunda conferência parou: mais 300 reportagens da Global Voices, 90 artigos da SciELO, até 480 notícias da Wikinotícias e os discursos dos deputados que faltam na lista. O sorteio não olha o texto. `scripts/experiments/v071_published.py --third` passa o `diagnose` em tudo.

Leio todos os avisos, se forem até 600. Se passarem disso, leio 400 sorteados e, além deles, todas as correções automáticas e todos os avisos graves.

Conta como **falso** o aviso em que o texto está certo como está, ou em que o descuido existe mas a forma oferecida está errada. Grafia de Portugal e grafia de antes de 2009 não contam como falso quando o aviso diz a regra brasileira de hoje. Caso duvidoso conta como falso. É o mesmo jeito de contar da v0.71.

### Critérios

1. No máximo **8%** de avisos falsos, e no máximo **0,4** por 10 mil palavras.
2. Correção automática errada: **zero**.
3. Nenhum tipo com dez avisos ou mais passa de **10%** de falsos. O que passar é corrigido na causa e medido de novo em textos novos, ou vira nota sem sugestão.
4. Dos avisos da v0.71 que somem hoje nesses textos, leio todos: no máximo **10%** podiam ter ficado.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.75.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Se o critério 1 passar, os documentos podem dizer o número medido como resultado dentro do limite, com o intervalo de 95%. Se reprovar, os limites trazem o número medido, como na v0.71, e a causa mais comum é corrigida sem nova afirmação.

## Resultado: reprovou

1.079 textos inteiros, 1.090.291 palavras. O programa deu 460 avisos, e li todos.

| Critério | Limite | Resultado | |
|---|---|---|---|
| 1. avisos falsos | 8%; 0,4 por 10 mil palavras | **12,6%** (58 de 460, intervalo de 95% de 9,9% a 16,0%); 0,53 por 10 mil | **reprovou** |
| 2. correção automática errada | zero | zero, em 2 | passou |
| 3. tipo com dez avisos ou mais | 10% de falsos | seis tipos acima | **reprovou** |
| 4. avisos da v0.71 que somem | 10% podiam ter ficado | nenhum aviso sumiu | passou |

O número da v0.71, 8,4%, era otimista: quem mede de novo em textos novos encontra 12,6%. Este é o número que os documentos passam a dizer.

Os tipos acima de 10%:

| Tipo | Falsos | A causa |
|---|---|---|
| `repeated_sentence` (nota) | 12 de 13 | passos de um método, refrão, o aviso que fecha cada página |
| `repeated_word` | 6 de 24 | a letra de uma canção só de vogais, uma fórmula |
| `number_clash` (nota) | 5 de 25 | "do logos", "whats app", frases em inglês |
| `singular_crase` | 2 de 12 | "com serenidade e respeito a decisão", "como ponto de referência a" |
| `missing_accent` | 11 de 75 | seis vezes o código "[ja]", de japonês, num artigo só; texto do século XVIII citado |
| `plural_agreement` (nota) | 4 de 30 | "uns aos outros melhor", "diversos cultural, política e socialmente" |

Corrigi as causas desses tipos e também "caso o façam estão", "foi/foram mencionado(s)", "nos DE das", "esta seção de análise", "faz a auto-critica" e o artigo de 7 mil palavras que virava "texto antigo" por citar "quasi" e "cousa". A frase repetida agora só vira nota quando está perto da outra (até quatro frases), ou quando é um parágrafo inteiro, próximo ou de 40 palavras ou mais.

Relidos com as correções, esses mesmos textos ficam com 13 dos 58 avisos falsos e perdem 1 dos 402 certos. Isso não mede nada: as correções foram feitas olhando para eles.

## Segunda leitura

`v071_build_published_corpora.py <estrato> fourth` continua os sorteios: mais 300 reportagens, 480 notícias e 90 artigos. Discursos não há mais. Leio todos os avisos dos três tipos que passaram do limite e ainda oferecem uma forma: `missing_accent`, `repeated_word` e `singular_crase`. Cada um tem de ficar em **10%** de falsos ou menos. O que passar disso vira nota.

Como o plano mandava, o critério 1 **não** ganha segunda tentativa: nenhum documento dirá que os avisos falsos ficaram abaixo de 12,6%.

### Resultado da segunda leitura: um tipo passou, dois viraram nota

870 textos novos, 921.034 palavras: 300 reportagens, 480 notícias e 90 artigos.

| Tipo | Falsos | | |
|---|---|---|---|
| `singular_crase` | 0 de 14 | 0% | passou |
| `missing_accent` | 9 de 60 | **15%** | virou nota |
| `repeated_word` | 6 de 31 | **19%** | virou nota |

Os falsos de `missing_accent` são verbos que têm o mesmo desenho ("uma origem que a distancia da mãe", "ele instancia o tipo"), palavras de outra língua, uma fórmula e duas vezes a palavra "época" escrita com o acento solto, separado da letra. Os de `repeated_word` são quatro vezes a unidade "kg kg⁻¹", num artigo só, "tanto tanto mais" e "novos novos movimentos sociais".

Como nota, o aviso continua a mostrar o lugar, e a mensagem ainda diz como a palavra se escreve. O que sai é a sugestão pronta para aplicar.

## Qualificação

| critério | limite | resultado |
|---|---|---|
| 1. avisos falsos em textos inteiros | 8%; 0,4 por 10 mil palavras | **reprovou**: 12,6% e 0,53 |
| 2. correção automática errada | zero | zero, em 2 |
| 3. tipo com dez avisos ou mais | 10% | **reprovou** na primeira leitura; na segunda, `singular_crase` 0 de 14, `missing_accent` 9 de 60 e `repeated_word` 6 de 31; os dois últimos viraram nota |
| 4. avisos da v0.71 que somem | 10% podiam ter ficado | nenhum sumiu |
| 5. tempo do `diagnose` | +5% | igual ao da v0.75, na mediana de seis medidas |
| 6. suíte inteira; nada corrigido sozinho | — | passa |

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Os textos são publicados, e por isso têm poucos descuidos: a conta não diz quantos avisos falsos saem num rascunho de estudante, nem quantos descuidos passam calados.

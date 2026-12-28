# Plano da v0.79: baixar os avisos falsos em texto publicado, e medir

Aberta em 28/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de abrir qualquer texto da conferência.

## O problema

A [v0.76](../v0.76/PLAN.md) contou 12,6% de avisos falsos em textos inteiros já publicados, com limite de 8%. Ela corrigiu as causas, mas não ganhou uma segunda medida da taxa. Depois vieram as regras da v0.77 e da v0.78. Ninguém sabe qual é a taxa de hoje.

## O que os textos conhecidos mostram

Nos 3.481 textos das três leituras anteriores, a v0.78 dá 1.215 avisos. Dos já lidos, 33 são falsos. Li também os 73 que não estavam nas listas antigas: um é duvidoso. **Isso não é medida**, porque as regras foram corrigidas olhando para esses textos.

| Aviso que sobrava | Causa | O que mudou |
|---|---|---|
| `repeated_sentence` | "Cury destaca que:" seguido do mesmo trecho citado antes; a tradução de uma postagem repetida | cala quando a linha de cima anuncia uma citação |
| `tense_switch` | "Então, ele perde numa ponta"; a fala que vem depois de "disse:" | "então" com vírgula conclui, não conta o tempo; depois de dois-pontos começa a fala de alguém |
| `old_hyphen` | "Atividades Agro-marítimas em Portugal", título de livro | título com maiúsculas é copiado como está |
| `pronoun_place` | "Me di cuenta de que a muchas personas les pasa" | olha mais palavras antes de tomar a frase por português |

Saem 9 avisos nesses textos: 8 falsos e um certo ("relator para Execuções Extra-judiciais da Organização das Nações Unidas").

## Conferência

Os textos são os do sorteio `fourth` de `scripts/v071_build_published_corpora.py`: 300 reportagens, 480 notícias e 90 artigos científicos. Discursos não há mais. A v0.76 lê neles só três tipos de aviso, com o código dela, e **nenhum conserto que saia daquela leitura entra na v0.79 antes desta medida**.

`scripts/experiments/v071_published.py <saída> --fourth` passa o `diagnose` em tudo. Leio todos os avisos, se forem até 600. Se passarem disso, leio 400 sorteados e, além deles, todas as correções automáticas e todos os avisos graves.

Conta-se como nas leituras anteriores: é **falso** o aviso em que o texto está certo como está, ou em que o descuido existe mas a forma oferecida está errada. Grafia de Portugal e grafia de antes de 2009 não contam como falso quando o aviso diz a regra brasileira de hoje. Caso duvidoso conta como falso.

### Critérios

1. No máximo **8%** de avisos falsos, e no máximo **0,4** por 10 mil palavras.
2. Correção automática errada: **zero**.
3. Nenhum tipo com dez avisos ou mais passa de **10%** de falsos.
4. Avisos da v0.78 que somem nesses textos: leio todos, e no máximo **10%** podiam ter ficado.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.78.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Se o critério 1 ou o 3 reprovar, há **uma** segunda tentativa, com os textos do sorteio `fifth`, depois de corrigidas as causas. Vale o número da segunda, e o da primeira fica escrito ao lado. Se reprovar de novo, os documentos dizem o número medido e a versão não promete nada.

## Resultado da primeira leitura: reprovou

870 textos novos, 921.034 palavras. O programa deu 437 avisos, e li todos.

| Critério | Limite | Resultado | |
|---|---|---|---|
| 1. avisos falsos | 8%; 0,4 por 10 mil palavras | **12,8%** (56 de 437, intervalo de 95% de 10,0% a 16,3%); 0,61 por 10 mil | **reprovou** |
| 2. correção automática errada | zero | zero, em 5 | passou |
| 3. tipo com dez avisos ou mais | 10% de falsos | `plural_agreement` 27 de 39, `repeated_word` 6 de 31, `missing_accent` 9 de 60, `pronoun_place` 3 de 23 | **reprovou** |
| 4. avisos da v0.78 que somem | 10% podiam ter ficado | 2 somem, os dois falsos | passou |

O grupo dos artigos científicos concentrou o erro: 41 de 110. Nas reportagens foram 14 de 252, e nas notícias, 1 de 75. Um artigo sozinho deu 17 avisos falsos, porque usa a gíria "os medida", dos presídios, do começo ao fim.

O que mudou depois da leitura:

| Causa | O que o programa faz agora |
|---|---|
| "os medida", 17 vezes no mesmo artigo | a mesma discordância três vezes ou mais é expressão do texto: cala |
| "business as usual", "mes représentations", "rouler à 60" | cala quando há palavra de outra língua ao lado |
| "kg kg⁻¹", "tanto tanto mais" | unidade e ênfase não são palavra repetida |
| "uma origem que a distancia da mãe", "ele instancia" | verbo, não nome sem acento |
| "época" com o acento solto, separado da letra | cala |
| "Tem mulheres que…", "Me libertei…" em entrevista ou trecho citado | é fala de alguém, não escolha de quem escreve |
| "Quanto os presidentes pressionam?", "longa e curta metragens", "no Sina Micro-blog", "(auto-móvel)" | cala |

Com isso, dos 1.643 avisos que o programa dava nos 4.351 textos já lidos, somem 49 dos 81 falsos e 2 dos certos. **Isso não é medida.**

## Segunda leitura

Congelada neste commit, antes de abrir os textos do sorteio `fifth`: 300 reportagens, até 480 notícias e 90 artigos. Leio todos os avisos, com os mesmos seis critérios.

Um acréscimo: a v0.76 transformou `missing_accent` e `repeated_word` em notas, porque passaram de 10%. Se um deles tiver dez avisos ou mais nesta leitura e ficar em **10% de falsos ou menos**, volta a ser sugestão, com a forma. Se não, continua nota.

## Resultado da segunda leitura: reprovou

870 textos novos, 914.584 palavras, medidos com o código de `186029b`. O programa deu 350 avisos, e li todos.

| Critério | Limite | Resultado | |
|---|---|---|---|
| 1. avisos falsos | 8%; 0,4 por 10 mil palavras | **9,1%** (32 de 350, intervalo de 95% de 6,6% a 12,6%); 0,35 por 10 mil | **reprovou** na porcentagem |
| 2. correção automática errada | zero | **1 em 9**: numa frase curta em francês, "difficile à maîtriser" virava "a maîtriser" | **reprovou** |
| 3. tipo com dez avisos ou mais | 10% de falsos | `plural_agreement` 7 de 27, `singular_crase` 3 de 14, `repeated_word` 3 de 25, `missing_accent` 6 de 56 | **reprovou** |
| 4. avisos da v0.78 que somem | 10% podiam ter ficado | some 1, e era falso | passou |
| 5. tempo do `diagnose` | +5% | +1,7% | passou |
| 6. suíte inteira; nada corrigido sozinho | — | passa | passou |

Por grupo: artigos científicos, 18 falsos em 97; reportagens, 13 em 179; notícias, 1 em 74.

**A queda de 12,8% para 9,1% não veio das correções.** Nestes mesmos textos a v0.78 dá 351 avisos, 33 deles falsos (9,4%). A diferença está nos textos sorteados. As causas de um sorteio quase não se repetem no seguinte: das 49 que sumiram nos textos já lidos, uma só apareceu aqui.

`missing_accent` (11%) e `repeated_word` (12%) passaram de 10% e **continuam como notas**. `singular_crase` tinha dado 0 falso em 14 na v0.76; somadas as duas leituras, são 3 em 28. Continua como sugestão, porque o plano não previa outra coisa, e a causa dos três foi corrigida.

### Corrigido depois da medida

Estas correções não contam no resultado acima.

| Causa | O que o programa faz agora |
|---|---|
| pedaço curto de um parágrafo em francês, inglês ou espanhol | vai com o parágrafo, se não tiver palavra só do português |
| "considerou-se como referência a rotina", "junto a parte do público" | não pede crase |
| "onda de de Broglie", "candidato/a a dirigente", "Z e e" | não é palavra repetida |
| "eu digito", "o republica com a permissão", "fortissimo" | não pede acento |
| "todos meio ruins", "os rasgo um a um", "dos iorubá" | não é falta de plural |
| "disse dias antes que o país não pode" | não pede subjuntivo |
| "reflete em nós é", "termo-chave", "renda" e "rendimento" na mesma sigla | cala |

Com elas, os 350 avisos ficam com 13 dos 32 falsos e com todos os 318 certos. **Isso não é medida.**

## Qualificação

| critério | limite | primeira leitura | segunda leitura, a que vale |
|---|---|---|---|
| 1. avisos falsos em textos inteiros | 8%; 0,4 por 10 mil palavras | **reprovou**: 12,8% e 0,61 | **reprovou**: 9,1% e 0,35 |
| 2. correção automática errada | zero | zero, em 5 | **reprovou**: 1 em 9 |
| 3. tipo com dez avisos ou mais | 10% | **reprovou** em quatro | **reprovou** em quatro |
| 4. avisos da v0.78 que somem | 10% podiam ter ficado | 2, os dois falsos | 1, falso |
| 5. tempo do `diagnose` | +5% | +1,7% | +1,7% |
| 6. suíte inteira; nada corrigido sozinho | — | passa | passa |

Como o plano mandava, os documentos dizem o número medido e a versão não promete nada.

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Textos publicados têm poucos descuidos: a conta não diz quantos avisos falsos saem num rascunho.

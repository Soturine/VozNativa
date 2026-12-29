# v0.93: menos avisos falsos em artigo científico

## Por que esta rodada

Na v0.91 os avisos falsos ficaram em 6,1% no conjunto dos textos publicados, mas **em artigos científicos eram 10,3%**: 20 em 202 avisos, somadas as duas leituras. Trabalho acadêmico é o uso principal do VozNativa, então o limite de 8% tem de valer ali também.

## O que muda

Li de novo os avisos dos 630 artigos dos sete sorteios anteriores e tratei as causas pela estrutura do texto:

| Causa | Exemplo | O que o programa faz agora |
|---|---|---|
| fala de entrevistado dentro do artigo | "nós tinha um barco só […] (E7)" | cala os avisos de gramática no trecho seguido da marca de quem falou: "(E7)", "(Entrevistada 3)", "(Jandira, 54 anos)" |
| citação de livro antigo | "tão pouco satisfactoria a relação […] do numero" | cala os avisos de acento dentro das aspas |
| sigla explicada com uma palavra diferente | "Directory of…" e "Diretório of Open Access Journals (DOAJ)" | é o mesmo nome |
| "as" e "os" que são pronomes | "junta as folhas e as dispersa", "enquanto as dificulta" | não pede plural |
| sujeito que vem antes de "entre eles" | "as diferenças entre eles serão ressaltadas" | não pede "ressaltados"; era um defeito da v0.92 |
| tempo composto | "tenham associado os conceitos" | não pede "aos" |
| qualidade dada a uma coisa | "tornar relativas as medidas" | não pede "às" |
| palavra de outra língua | "so far", "praxis" | cala |

Nos artigos já lidos saem 17 avisos e nenhum entra. Nenhum dos 17 apontava descuido de quem escreveu o artigo. Em 120 mil parágrafos de fórum, sai só "So far, so good". **Nada disso é medida**: as correções foram feitas olhando esses textos.

### Tentado e não adotado

O adjetivo depois de "das", "nos" e "pelas" (N67) era visto em 102 de 400 erros plantados. Uma regra que olha se há outro nome antes acha mais plantados, mas em 5.711 textos publicados e 156 mil parágrafos de fórum **não achou nenhum caso real a mais**. Saiu: só servia para o erro que eu mesmo plantei.

## Conferência

Os textos são os 180 artigos do sorteio `eighth` de `scripts/v071_build_published_corpora.py` (SciELO Brasil, CC BY, 2026), nenhum repetido dos anteriores. O programa de coleta imprime só contagens, e nenhum texto foi aberto antes deste commit. `scripts/experiments/v071_published.py <saída> --eighth` passa o `diagnose` em tudo, com esta versão e com a v0.92. Leio todos os avisos.

É **falso** o aviso em que o texto está certo como está, ou em que o descuido existe mas a forma oferecida está errada. Grafia de Portugal e grafia de antes de 2009 não contam como falso quando o aviso diz a regra brasileira de hoje. **Descuido em fala transcrita conta como falso.** Caso duvidoso conta como falso.

### Critérios

1. No máximo **8%** de avisos falsos.
2. Correção automática errada: **zero**.
3. Nenhum tipo com dez avisos ou mais passa de **10%** de falsos.
4. Avisos da v0.92 que somem nesses textos: leio todos, e no máximo **um** podia ter ficado.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.92.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Se o critério 1, 2 ou 3 reprovar, há **uma** segunda tentativa, com os 180 artigos do sorteio `ninth`, depois de corrigidas as causas. Vale o número da segunda, e o da primeira fica escrito ao lado. Se reprovar de novo, os documentos dizem o número medido e a versão não promete nada.

### Primeira leitura: reprovada

180 artigos do sorteio `eighth`, 1.039.802 palavras, 335 avisos (338 na v0.92). Li todos.

| Critério | Resultado | |
|---|---|---|
| 1. avisos falsos | **50 de 335, 14,9%** (limite 8%) | reprovado |
| 2. correção automática errada | **1 caso duvidoso**, contado como errado: "devido as variáveis deste estudo **serem** qualitativas" recebeu "às" sozinho, e com verbo adiante quem decide é a pessoa | reprovado |
| 3. nenhum tipo com 10 ou mais acima de 10% | plural 8 de 22, crase antes de singular 4 de 20, acento 2 de 14, palavra separada 7 de 34 | reprovado |
| 4. avisos que sumiram | 3, todos em fala ou em livro antigo citado | passou |

De onde vieram os 50: 14 em fala de entrevistado ou comentário copiado entre aspas; 4 em que a forma oferecida era outra ("pré-concebido" em vez de "preconcebido"); 3 em hífen de propósito ("re-ação"); 3 em "micro-meso"; 4 em crase que ali é opcional ou não cabe; 2 em "seção de análise", que virava "sessão"; 3 em manuscrito medieval; o resto, um caso de cada.

Tratei as causas pela estrutura do texto e escrevi um teste com cada uma, sempre ao lado de um descuido parecido que tem de continuar apontado. Nos mesmos artigos sobram 294 avisos. Esse número **não é medida**: as correções foram feitas olhando esses textos. Vale a segunda leitura, com os 180 artigos do sorteio `ninth`, que não foram abertos até este commit. Os critérios são os mesmos.

### Segunda leitura: reprovada de novo

180 artigos do sorteio `ninth`, 1.056.130 palavras, 238 avisos (249 na v0.92). Li todos.

| Critério | Resultado | |
|---|---|---|
| 1. avisos falsos | **33 de 238, 13,9%** (limite 8%; intervalo de 95%: 10,0% a 18,8%) | reprovado |
| 2. correção automática errada | nenhuma, em quatro | passou |
| 3. nenhum tipo com 10 ou mais acima de 10% | crase antes de singular 5 de 19, acento 5 de 32 | reprovado |
| 4. avisos que sumiram | 11; dez eram falsos, e um apontava descuido de verdade, copiado numa citação ("as necessidade presentes") | passou, no limite |
| 5. tempo do `diagnose` | igual ao da v0.92 | passou |
| 6. suíte inteira; nada corrigido sozinho | passa | passou |

**Nos mesmos artigos, a v0.92 dava 43 falsos em 249 (17,3%).** Houve melhora, mas o limite não foi atingido, e a versão não promete taxa nenhuma. Somadas as duas leituras, são 83 falsos em 573 avisos (14,5%).

De onde vieram os 33:

| Causa | Casos | Exemplo |
|---|---:|---|
| fala de entrevistado que escapou da marca | 9 | "Tentar despoluir aonde nós sempre existimos" |
| citação em grafia antiga ou em outra língua | 7 | "historia magistra vitae" |
| palavra partida quando o texto saiu do PDF | 2 | "dos anúncio s" |
| a própria regra | 15 | "não associada a doença isquêmica", "crescimento de pelos masculino", "até que esta coincida com o eixo" |

As causas ficam para a próxima rodada, porque corrigir aqui mudaria o programa que foi medido.

## Segunda medida: texto sem revisão

Os números de avisos falsos vêm todos de texto publicado, que alguém já revisou. Falta saber quanto o programa erra em **texto que ninguém revisou**, que é o que as pessoas de fato colam nele.

**Método, escrito antes de sortear.** Passo o `diagnose` desta versão em 40.000 parágrafos do Stack Overflow em português, 10.000 de cada uma das quatro partes, sorteados com a semente 93. Dos avisos que saem, sorteio 300 com a mesma semente e leio todos, com a mesma regra de leitura da conferência. Os números vão por tipo.

**Não há limite a passar**: é a primeira vez que isso é medido. O número vai para a documentação como sair. As causas que eu corrigir depois não mudam o número.

Ressalva: as regras de escrita apressada (v0.87 a v0.92) foram feitas olhando partes desse mesmo fórum. O número pode ser melhor do que seria noutro tipo de rascunho.

### Resultado em texto sem revisão

40.000 parágrafos, 1.018.880 palavras. O programa deu 7.837 avisos, em 5.562 parágrafos: 77 por 10 mil palavras.

| | Lidos | Falsos | Taxa | Intervalo de 95% |
|---|---:|---:|---:|---|
| todos os avisos sorteados | 300 | 4 | **1,3%** | 0,5% a 3,4% |
| só palavra sem acento (`missing_accent`) | 181 | 2 | 1,1% | — |
| todos os outros tipos | 119 | 2 | 1,7% | 0,5% a 5,9% |
| correções automáticas (todas, sem sorteio) | 27 | 0 | zero | — |

Os quatro falsos: "video" em inglês ("video display terminal"); "radio", o campo do HTML; "os pelos enquanto", em que "pelos" é cabelo; e "funções que esta na parte nativa", em que o certo é "estão", e não "está".

**Por que é tão menor que em texto publicado:** porque há muito mais descuido verdadeiro para apontar, e não porque o programa erre menos. Contado por palavra, ele erra mais aqui: cerca de 1 aviso falso em 10 mil palavras, contra 0,3 em texto publicado. Mas para cada um há uns 75 certos, e em texto já revisado os poucos avisos que saem são quase todos dos casos difíceis.

## O que isso não prova

A leitura é de quem escreveu as regras, e o fórum é um só tipo de escrita.

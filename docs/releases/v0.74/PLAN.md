# Plano da v0.74: o acento que falta em "quanto a história do bairro"

Aberta em 28/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O defeito

Escrevi 112 frases com descuidos comuns do dia a dia. A v0.73 se cala em 60. A falta mais frequente nos textos reais é a crase antes de um nome no singular: em 573 mil trechos já lidos, "quanto a história do bairro" aparece uma vez para cada três "quanto à história do bairro". O programa só via o caso do plural ("graças as chuvas").

| Tipo | Exemplo | Sugestão |
|---|---|---|
| `singular_crase` | "quanto a história do bairro", "pertence a mesma turma", "fomos a praia" | à |
| `distance_a` | "fica há 20 km da capital" | a |
| `tampouco` | "não veio, e tão pouco avisou" | tampouco |
| `long_participle` | "o prêmio foi entregado" | entregue |

Antes de um nome no singular, a crase nem sempre cabe: "direito a educação" está certo, porque fala da educação em geral. Por isso o programa só avisa quando a frase diz **qual** é a coisa: "a história **do bairro**", "a **mesma** turma". "Devido a chuva forte" continua sem aviso.

Tudo entra como **sugestão**; nada passa a ser corrigido sozinho.

## Desenvolvimento

As regras foram escritas sobre trechos já lidos. Li ali os 109 achados dos três tipos raros e 170 dos cerca de 1.200 de crase. Os falsos vinham de poucas causas, já corrigidas: "problema" tomado por feminino; "tinha pela frente a favorita da prova"; "o quanto a área cresceu"; "ir até a praia", que aceita as duas formas.

Das 1.309 formas aplicadas ali, o `compare` só reprovou a que estava dentro de aspas.

## Conferência

Depois deste commit, `v074_crase.py collect --split conf` colhe parágrafos em um terço das páginas (número divisível por três) de seis arquivos de artigos e dos dois de conversa da Wikipédia de 01/12/2026. As próprias regras escolhem os parágrafos, mais um em cada 300 ao acaso. Fica de fora toda página de que alguma rodada guardou trecho.

Leio até **50** achados de cada tipo e fonte, um por página. De crase, no máximo três com a mesma palavra antes e depois do "a".

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`). Caso duvidoso conta como errado.
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos, e a página das regras diz que a medida é pequena. Tipo sem nenhum achado: sai.
3. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação, em pelo menos 1.000 formas (`--split forms`, que ninguém lê).
4. Achado da v0.73 que some sem outro no lugar: **zero**.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.73, na mediana de seis medidas, três em cada ordem.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

## Resultado da conferência: passou

Colhi 2.802 parágrafos de páginas que nenhuma rodada tinha usado. Li os 177 achados sorteados; caso duvidoso contou como errado. Nenhum achado da v0.73 sumiu.

| Tipo | Errados | |
|---|---|---|
| `singular_crase` | 4 de 100 | 4% |
| `long_participle` | 2 de 44 | 5% |
| `tampouco` | 1 de 17 | 6% |
| `distance_a` | 0 de 16 | 0% |

Os erros de crase: "como no ano anterior a sede havia sido transferida", "receberam de volta a indiferença do governante", "devido a tamanha gravidade", "vê como equivalentes a realização e a significação". As quatro causas foram corrigidas depois da leitura, e o conserto só cala. Ao ler o que ele calou, vi que "trazer de volta a ideia" era o falso mais comum: 31 dos 41 achados que saíram, de 4.771. Junto saíram cinco avisos certos, como "no ano anterior a Copa".

Formas oferecidas e aplicadas: 4.655. O `compare` reprovou 2, as duas dentro de citação.

Descuidos plantados em texto publicado: o programa vê 55 de 56 "foi entregado", 18 de 34 "tão pouco" e 29 de 150 "a" sem crase. Esse último número é baixo de propósito: sem algo que diga qual é a coisa, a crase pode não caber, e o programa se cala.

## Qualificação

| critério | limite | resultado |
|---|---|---|
| 1. achados errados, por tipo | 10% | crase 4%, particípio 5%, "tampouco" 6%, distância 0% |
| 2. tipo com menos de dez achados | todos certos | não houve |
| 3. forma oferecida que faz o `compare` reprovar, fora de citação | zero | zero, em 4.655 |
| 4. achado da v0.73 que some sem outro no lugar | zero | zero |
| 5. tempo do `diagnose` | +5% | 2,2% a mais |
| 6. suíte inteira; nada corrigido sozinho | — | passa |

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Wikipédia não é redação de escola nem e-mail de trabalho.

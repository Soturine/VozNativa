# Plano da v0.55: ler um PDF como quem o escreveu, e a crase que sobra

Aberta em 27/12/2026, junto com o fim da v0.54, por ordem permanente do mantenedor. Este plano foi gravado antes do sorteio da conferência.

## O defeito

Uma medição em documentos acadêmicos privados, feita só na máquina do mantenedor ([PRIVATE_PILOT](../../evaluation/PRIVATE_PILOT.md)), mostrou dois problemas que os textos das outras rodadas escondiam.

**O PDF.** O `pdf extract` usa o `pypdf`, que não diz onde cada letra está na página. Por isso o cabeçalho de toda página, o número da página, os números de linha de um manuscrito e as tabelas inteiras entravam no meio dos parágrafos, como texto a corrigir. Palavras saíam partidas ("ág ua"). O item de uma lista que termina em ponto e vírgula era tomado por código. E um trecho copiado de uma coluna estreita era tomado por verso, o que desliga a correção.

**A crase e o acento.** O `diagnose` não via "à essa oficina", "superior à 20 kg", "à serem trocadas", "à um depósito" nem "compra-la". E mandava pôr um "s" em "a solda os une".

## A mudança

1. **Leitura pela posição das letras**, com o `pypdfium2` (licenças BSD e Apache), opcional. Cabeçalho, rodapé, número de página e número de linha vão para a lista `set_aside`; tabela e texto de figura, para `protected`, com marcador `[[TAB-p-n]]` no lugar. O parágrafo continua de uma coluna para a outra e depois de uma figura. Sem o `pypdfium2`, o `pypdf` continua valendo, e o relatório diz o que ele não vê.
2. **Palavra cortada no fim da linha** é unida pelo que o documento e a contagem de palavras já conhecem; um palpite é listado.
3. **Coluna estreita não é verso.**
4. **Crase:** sai sozinha antes de número, de verbo e de palavra que não aceita artigo; antes de plural vira sugestão. Ficam de fora a hora, o ordinal, o nome que começa com número, "saiu à toda" e "da página 12 à 19". Com tempo ("à 30 anos"), a sugestão diz que pode ser "há".
5. **Acento do infinitivo:** "compra-la" → "comprá-la". Com verbo que pode ser uma ordem ("reporte-los"), só sugestão.
6. **"A solda os une"** não recebe mais o aviso de concordância.
7. **O `compare`** lia "à uma oficina" como uma hora, e reprovava a própria correção. Agora só é hora quando o que vem depois permite.

O `PyMuPDF` lê tão bem quanto (18 palavras partidas nos cinco PDFs do piloto, contra 5 do `pypdfium2` e 230 do `pypdf`), mas a licença AGPL não serve para um pacote MIT.

## Desenvolvimento

40 artigos da SciELO (CC BY), com o PDF ao lado da página do mesmo artigo. A página diz o que é parágrafo e o que é tabela, então ninguém precisa rotular. Dois PDFs vieram cortados no download e não contam.

| | 0.54 | nova |
|---|---|---|
| parágrafos que saem inteiros num parágrafo só | 1.431 de 1.907 | 1.745 de 1.903 |
| linhas de tabela dentro do texto a corrigir | 969 de 1.096 | 9 de 1.096 |
| palavras partidas | 434 | 40, das quais 28 são "a gente" |
| letras lidas que somem | — | 0 |

O total de parágrafos muda porque a medida deixou de contar o texto que está dentro de uma tabela.

Crase e acento: metade dos parágrafos com algum dos padrões em três wikis pequenas (Wikilivros, Wikiversidade, Wikinotícias). Li cerca de 350 das 591 correções. Saíram da regra, por essa leitura: "à 30 anos", "foi à 25 de Março", "da página 12 à 19", "Castilla-La Mancha", sílabas separadas e francês. Em 5.952 textos publicados que o projeto já tinha lido, as regras acham poucas dezenas de casos: texto revisado quase não tem esse erro.

## Conferência

Depois deste commit:

- **PDF:** `v055_pdf_pairs.py collect` sorteia 60 artigos de 2024 que nenhum manifesto do projeto cita, com o PDF e a página. `measure` lê com as duas versões.
- **Crase e acento:** `v055_accents.py` procura os padrões em duas partes da Wikipédia de 01/12/2026: artigos e páginas de conversa. `sample` sorteia, uma por página, até 75 correções, 40 sugestões e 40 avisos que deixaram de sair, de cada fonte. Leio todos.

### Critérios

1. Parágrafos inteiros: pelo menos **88%**, e **10 pontos** acima da 0.54.
2. Linhas de tabela no texto a corrigir: no máximo **5%**.
3. Palavras partidas: no máximo **um quarto** das da 0.54.
4. Parágrafo da página que vai parar numa tabela protegida: no máximo **2%**. Linha de parágrafo posta de lado como cabeçalho: no máximo **10** nos 60 artigos.
5. Letras lidas que somem: **zero**, em todos os artigos.
6. Tempo de leitura: **não** maior que o da 0.54.
7. Correções automáticas erradas: no máximo **2%** das lidas.
8. Sugestões erradas: no máximo **10%** das lidas.
9. Avisos de concordância que deixam de sair e eram erro de verdade: no máximo **2**.
10. Textos corrigidos que o `compare` reprova: **zero**, nos parágrafos sorteados e nas páginas dos 60 artigos.

Se um critério falhar, a parte que falhou sai ou tem uma segunda tentativa, com textos novos (`--second`). As duas partes são julgadas em separado.

## Resultado do PDF (`e32273c`): passou

60 artigos de 2024 ([manifesto](../../../evals/v055/SCIENCE_PDF_MANIFEST.json), sem o texto deles), 3.184 parágrafos, 692 linhas de tabela. Evidência em `v055-pdfconf`.

| critério | limite | 0.54 | nova | |
|---|---|---|---|---|
| 1. parágrafos inteiros | 88% e +10 pontos | 2.493 (78,3%) | 3.005 (94,4%) | passou |
| 2. linhas de tabela no texto a corrigir | 5% | 596 (86,1%) | 6 (0,9%) | passou |
| 3. palavras partidas | um quarto | 2.687 | 31 | passou |
| 4. parágrafo preso em tabela; linha posta de lado | 2%; 10 | 1; 0 | 4 (0,1%); 0 | passou |
| 5. letras lidas que somem | 0 | — | 0 | passou |
| 6. tempo de leitura | não maior | 85,5 s | 56,8 s | passou |
| 10. páginas corrigidas que o `compare` reprova | 0 | 0 | 0 | passou |

**A primeira leitura não valeu.** As duas versões deram números idênticos: a ferramenta que sorteia os artigos já tinha carregado o pacote novo, e a medição da antiga usou o mesmo. Corrigi o medidor, que agora recusa o pacote errado, e li de novo os mesmos PDFs, sem mexer na regra nem nos limites. A leitura inválida ficou guardada na evidência.

**Dois artigos pioraram**: de 22 para 6 parágrafos inteiros em 63, e de 51 para 43 em 58. No primeiro, a linha mistura duas fontes do mesmo tamanho com caixas de alturas diferentes, e o parágrafo é partido. O conserto ficou para a v0.56, com artigos novos.

**Um defeito achado depois da conferência.** Um dos 40 artigos novos colhidos para a v0.56 era "ilegível": quando as linhas de uma coluna começam todas em posições diferentes, a leitura parava com erro. A 0.54 lia esse PDF. O conserto entrou aqui, com teste, e só muda o caso que antes parava: nos 60 artigos da conferência, o resultado é o mesmo, artigo por artigo.

## Resultado da crase e do acento (`e32273c`): reprovou

16.256 parágrafos, um oitavo das páginas com algum dos padrões; 238 itens lidos. Evidência em `v055-accconf`.

| critério | limite | resultado | |
|---|---|---|---|
| 7. correções automáticas erradas | 2% | **11 de 150 (7,3%)** | **falhou** |
| 8. sugestões erradas | 10% | 2 de 80 | passou |
| 9. avisos de concordância perdidos que eram erro | 2 | 0 de 8 | passou |
| 10. parágrafos corrigidos que o `compare` reprova | 0 | 0 de 150 | passou |

As 11 erradas têm três causas:

- **o número esconde um nome feminino** (4): "acesso à 2. Bundesliga", "à 4º condição"; também "versões anteriores à 5.5" e "vinculado à 15a. Região", vistas depois na lista inteira;
- **o verbo não era infinitivo** (4): "Chuck tenta-lo" quer dizer "tenta-o", não "tentá-lo";
- **outros usos de "à"** (3): "à um mês atrás" pede "há", "às cada vez mais claras diferenças" está certo, e "chegou à posição 19 e à 31" também.

## Segunda tentativa

A regra ficou mais estreita, e só corrige sozinha quando há certeza:

- número: no fim de um intervalo ("de 1912 à 1916"), com unidade ou plural depois ("à 300 cópias"), ou um ano. Ordinal e nome com número não recebem aviso; o resto é sugestão;
- infinitivo: só depois de algo que o pede ("para", "quero", "tive que", "é melhor", "comprar e"). O resto é sugestão, com as duas formas;
- "à um mês", "à um bom tempo", "à 30 segundos": sugestão que cita "há". "Cada vez mais" não recebe aviso.

Nos textos da primeira conferência, que agora são desenvolvimento, as 11 erradas deixam de ser corrigidas, e 122 das 139 certas continuam. Uma constante do módulo definida duas vezes quase mudou outra regra sem aviso; um teste agora proíbe isso.

**Conferência:** `v055_accents.py collect --second`, com duas partes da Wikipédia que estas regras nunca leram, depois deste commit. Os critérios 7 a 10 e a amostra são os mesmos. Se falhar de novo, as correções automáticas de número e de infinitivo viram sugestão.

**Resultado (`b5eb7dc`): reprovou de novo, por menos.** 13.972 parágrafos novos, 231 itens lidos. Evidência em `v055-accconf2`.

| critério | limite | resultado | |
|---|---|---|---|
| 7. correções automáticas erradas | 2% | **5 de 150 (3,3%)** | **falhou** |
| 8. sugestões erradas | 10% | 3 de 80 | passou |
| 9. avisos de concordância perdidos que eram erro | 2 | 0 de 1 | passou |
| 10. parágrafos corrigidos que o `compare` reprova | 0 | 0 de 150 | passou |

As erradas: "da categoria 2.5 à 2.3", duas vezes, que estava certo; "só à uma coisa a fazer", duas vezes, que pedia "há"; e "compensada-lo", que não é infinitivo.

**O que entra no produto.** Como o plano previa, nada disso corrige sozinho: vira sugestão, com a forma certa. A parte "à essa" e "à um" também passou do limite por conta própria, então vale para ela também. "À partir" e as outras regras antigas de crase continuam iguais. Na versão final, das 230 correções e sugestões lidas na segunda conferência, 222 são sugestões certas, 6 são sugestões erradas (2,6%) e 2 deixaram de sair.

## O que isso não prova

- Os PDFs são de editora. Tese, relatório e manuscrito com número de linha só foram vistos no piloto privado e em páginas desenhadas para os testes.
- Quem lê as correções é quem escreveu a regra.
- PDF escaneado continua sem leitura: não há OCR.

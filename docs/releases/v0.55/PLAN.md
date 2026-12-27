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

## O que isso não prova

- Os PDFs são de editora. Tese, relatório e manuscrito com número de linha só foram vistos no piloto privado e em páginas desenhadas para os testes.
- Quem lê as correções é quem escreveu a regra.
- PDF escaneado continua sem leitura: não há OCR.

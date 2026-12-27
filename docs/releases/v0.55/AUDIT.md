# Auditoria da v0.55

Um PDF agora vira texto que se pode revisar. E o `diagnose` passa a ver erros de crase e de acento comuns em trabalho acadêmico, sem corrigir nenhum deles sozinho.

## O que muda para quem usa

**PDF** (`voznativa pdf extract`, com o `pypdfium2` instalado):

- cabeçalho, rodapé, número de página e número de linha ficam fora do texto, numa lista à parte;
- a tabela vira um marcador, e o conteúdo dela fica guardado;
- o parágrafo cortado pela página ou por uma figura volta a ser um só;
- a palavra partida no fim da linha é unida, e o que foi palpite é listado.

Sem o `pypdfium2`, a leitura antiga continua valendo, e o relatório avisa o que ela não vê.

**Crase e acento** (`voznativa diagnose`), sempre como sugestão:

- "superior à 20 kg", "entregue à essa oficina", "peças à serem trocadas", "de 1912 à 1916";
- "cedido à moradores", em que cabem "às" ou "a";
- "é preciso compra-la" → "comprá-la";
- "a solda os une" não recebe mais o aviso de que falta um "s".

O `compare` lia "à uma oficina" como uma hora, e não lê mais.

## Resultado

**PDF**, em 60 artigos novos, com a página do mesmo artigo como gabarito ([PLAN](PLAN.md#resultado-do-pdf-e32273c-passou)):

| | 0.54 | 0.55 |
|---|---|---|
| parágrafos que saem inteiros | 2.493 de 3.184 (78,3%) | **3.005 (94,4%)** |
| linhas de tabela no meio do texto | 596 de 692 | **6** |
| palavras partidas | 2.687 | **31** |
| letras lidas que somem | — | 0 |
| tempo de leitura | 85,5 s | 56,8 s |

**Crase e acento: a correção automática reprovou duas vezes** ([PLAN](PLAN.md#segunda-tentativa)). Errou 11 de 150 na primeira conferência e 5 de 150 na segunda, com limite de 2%. Por isso ela saiu, e ficou a sugestão: na segunda conferência, 222 certas e 6 erradas.

## Limites

- Os PDFs da conferência são de editora. Tese, relatório e manuscrito só foram vistos num piloto privado, do qual nada é publicado além de totais.
- PDF escaneado continua sem leitura: não há OCR.
- Um artigo em que a linha mistura duas fontes ainda sai com os parágrafos partidos. O conserto está na v0.56.
- Quem leu as sugestões foi quem escreveu a regra, e os textos são da Wikipédia.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

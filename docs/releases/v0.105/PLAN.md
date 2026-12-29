# v0.105: comentar um PDF em cima das palavras

## Por que esta rodada

Muita gente recebe e devolve texto em PDF. Até aqui, a revisão de um PDF saía como uma notinha no canto de cada página, e a pessoa tinha de procurar o trecho. E a lista curta da v0.104, que evita respostas cortadas, só existia para Word.

## O que muda

| Antes | Agora |
|---|---|
| `[{"page": 3, "text": "..."}]`: uma nota no canto da página | com `"quote": "umas palavras da página"`, as palavras ficam destacadas, com o comentário nelas |
| a cópia não era relida | se o texto da cópia não for o do original, nada é entregue |
| `pdf extract` só em JSON | `--list`, `--warnings` e `--from`, como no Word |

O trecho citado precisa aparecer uma vez só na página. Se não aparece, ou se repete, nada é gravado e o erro diz quais trechos arrumar. Quebra de linha, hífen de fim de linha, espaços, número de linha na margem e mudança de página não atrapalham a busca.

Duas regras de cuidado vieram do ensaio, antes da medida. PDF que o dono protegeu é recusado, porque a cópia sairia sem a proteção. Se o PDF é assinado, o relatório diz que a assinatura não vale na cópia.

## Conferência

Quarenta PDFs públicos em português, do Zenodo, com licença CC BY, que ninguém abriu (`scripts/v105_build_pdf_files.py`). De cada um saem até 30 trechos sorteados, com semente 105, de 3, 6 ou 12 palavras (`scripts/experiments/v105_pdf_marks.py`).

O lugar da marca é julgado por outro leitor: o pdfium diz que letras estão dentro das caixas gravadas na cópia. Cada página marcada também é desenhada antes e depois.

### Critérios

1. **Lista.** Nenhum parágrafo perdido, repetido ou cortado, e os mesmos avisos de `diagnose`.
2. **Lugar.** Nenhuma marca em lugar errado (menos de 80% das letras iguais às do trecho). Trechos que estão numa página só e não são achados: no máximo 2%.
3. **Cópia.** Nenhuma página muda fora das marcas, nenhuma anotação anterior se perde, nenhum erro não tratado.
4. **Agente.** Quatro sessões com o mesmo pedido e o mesmo PDF: duas com a Skill da v0.104 e duas com a nova. O PDF é o documento da v0.104, com 12 descuidos sorteados, gravado em PDF pelo Word. Com a nova, as duas entregam a cópia comentada, com o texto igual ao do original; os descuidos comentados, somados, não são menos que com a anterior; e cada comentário de descuido está em cima da palavra.
5. A suíte inteira passa.

Se o 4 falhar, os comandos saem, a Skill fica como estava, e o resultado é dito como foi.

### Confirmação do critério 4

O critério 4 falhou por um descuido: 22 de 24 com a Skill nova, 23 de 24 com a anterior. Nas duas sessões novas faltou o mesmo, uma palavra errada no resumo em inglês: o agente a viu, contou na resposta e não comentou no PDF. A Skill não dizia onde vai a dúvida. Agora diz: num comentário também, porque comentário não muda o texto.

A confirmação usa outro documento público, com outros 12 descuidos sorteados (semente 1052), e quatro sessões novas, duas de cada lado. O critério é o mesmo, sem folga. Se falhar, a Skill fica como estava na v0.104.

## O que isso não prova

- Que o agente acha mais erros. São oito sessões, com dois documentos.
- Que todo programa mostra o destaque do mesmo jeito. O desenho é conferido com o pdfium, o leitor do Chrome e do Edge.
- Nada sobre PDF escaneado: sem texto, não há o que destacar.

## Resultado

**Passou, com o critério 4 só na confirmação.**

| Critério | Resultado |
|---|---|
| 1. Lista | 7.477 parágrafos de 40 PDFs, nenhum perdido, repetido ou cortado; os mesmos 97 avisos |
| 2. Lugar | 1.169 trechos sorteados: 1.098 marcados, nenhum em lugar errado; 71 recusados porque se repetem na página; nenhum sem achar |
| 3. Cópia | 596 páginas marcadas, nenhuma mudou fora das marcas; nenhuma anotação perdida, nenhum erro |
| 4. Agente, primeira medida | **reprovou por um**: 22 de 24 com a Skill nova, 23 de 24 com a anterior |
| 4. Agente, confirmação | passou: 24 de 24 dos dois lados, todos em cima da palavra, com o texto igual ao do original |
| 5. Suíte | passa |

| Duas sessões de cada lado, somadas | Skill da v0.104 | Skill nova |
|---|---:|---:|
| tempo, primeiro documento | 187 s | 90 s |
| tempo, segundo documento | 110 s | 87 s |
| texto escrito pelo agente, em tokens, nos dois | 26.944 | 16.403 |

**O que não melhorou:** o número de descuidos comentados é o mesmo. A Skill anterior também punha os comentários nas palavras, mas escrevendo um programa na hora, com uma biblioteca que calhou de estar instalada. Em outra máquina, sobraria a nota no canto da página.

Dos 62 PDFs com a licença, 22 ficaram de fora da amostra por serem curtos ou longos demais, escaneados ou em outra língua.

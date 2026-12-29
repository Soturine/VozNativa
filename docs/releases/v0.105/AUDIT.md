# Auditoria da v0.105

## O que muda

- `pdf annotate` aceita umas palavras da página: `[{"page": 3, "quote": "os barco saiu", "text": "“os barcos saíram”"}]`. Elas ficam destacadas na cópia, com o comentário nelas. `--author` põe o nome de quem comenta. Sem `quote`, a nota continua no canto da página.
- O trecho precisa aparecer uma vez só na página. Se não, nada é gravado, e o erro diz de uma vez todos os trechos que é preciso arrumar.
- Quebra de linha, hífen, número de linha na margem, figura no meio e mudança de página não atrapalham a busca.
- Quando há destaques, a cópia é relida antes de ser entregue: se o texto dela não for o do original, nada sai.
- `pdf extract` ganhou `--list`, `--warnings` e `--from`, como no Word.

## Defeito corrigido

Comentar um PDF que o dono protegeu contra mudanças gerava uma cópia **sem a proteção**. Agora o comando recusa e diz o que fazer. Se o PDF é assinado, o relatório avisa que a assinatura não vale na cópia.

## Resultado

| 40 PDFs públicos que ninguém tinha aberto | Resultado |
|---|---|
| trechos sorteados | 1.169 |
| marcados no lugar certo | 1.098 de 1.098 |
| recusados porque se repetem na página | 71 |
| não achados | 0 |
| páginas que mudaram fora das marcas | 0 de 596 |

**Com o agente**, dois documentos com 12 descuidos sorteados cada, duas sessões de cada lado:

| | Skill da v0.104 | Skill nova |
|---|---:|---:|
| descuidos comentados, primeiro documento | 23 de 24 | 22 de 24 |
| descuidos comentados, segundo documento | 24 de 24 | 24 de 24 |
| tempo, nos dois | 297 s | 177 s |

No primeiro documento a Skill nova **reprovou por um**: o agente viu um erro no resumo em inglês, contou na resposta e não comentou no PDF. A Skill passou a dizer que a dúvida também vai num comentário, e a confirmação usou o segundo documento.

## Limites

- O agente comentou os mesmos descuidos, em menos tempo. Oito sessões não medem taxa.
- O desenho do destaque foi conferido com o pdfium, o leitor do Chrome e do Edge.
- PDF escaneado não tem texto, e nele só cabe a nota no canto da página.

# Auditoria da v0.103

## O que muda

- `diagnose tese.docx` e `compare original.docx copia.docx` leem o arquivo direto, com as notas, o cabeçalho e o rodapé. Antes, era preciso tirar o texto para um `.txt`. O mesmo vale para `.pdf`.
- Em Word, cada aviso diz em `place` o parágrafo e a posição nele. O parágrafo é o mesmo id que `docx apply` usa. Em PDF, o aviso diz a página.
- O que não foi lido, como imagem, comentário ou página sem texto, aparece em `source.not_read`. `compare --plain` avisa que algo ficou de fora.
- `docx extract --text texto.txt` tira o texto para os outros comandos.

## Resultado

| 69 arquivos Word públicos | Resultado |
|---|---|
| avisos do arquivo iguais aos do texto tirado dele | 112 de 112 |
| avisos que levam à palavra certa no parágrafo | 112 de 112 |
| cópias com um "não" a mais, comparadas direto | 68 de 68 vistas, com a mesma resposta que nos textos |

**Com o agente.** Na v0.102, ele digitava o capítulo de novo em dois arquivos só para comparar. Em duas sessões com os mesmos pedidos, agora ele compara os arquivos direto. As 12 correções saíram nas duas, com 31% menos texto escrito pelo agente. Duas sessões não medem taxa.

## Limites

- PDF não entrou na medida, só em teste: a leitura é a mesma do `pdf extract`, sem OCR.
- Os outros comandos continuam só com texto.
- Comentário de outra pessoa fica de fora de propósito.

# Auditoria da v0.102

## O que muda

Com `--track`, cada correção entra no Word como **alteração controlada**. A pessoa aceita ou recusa uma a uma. `--author "Nome"` diz quem aparece ao lado da mudança; sem ele, aparece "VozNativa".

Vale em `docx apply` e em `rewrite --docx-out`, no corpo e nas notas. Sem `--track`, a cópia sai já corrigida, como antes.

Antes de entregar, o programa confere os dois lados: aceitar tudo dá a cópia corrigida, e recusar tudo dá o original. `docx check` faz a segunda conferência em qualquer cópia marcada pelo programa.

## Resultado

| O que foi testado | Resultado |
|---|---|
| 29 arquivos públicos que ninguém tinha aberto | 4.948 mudanças marcadas, nenhuma errada, nenhuma recusada por causa das marcas |
| um arquivo aberto no Word 16 | 6 marcas; aceitar deu o texto corrigido, recusar deu o original |
| 5.000 parágrafos montados ao acaso | nenhum caso errado |

Nos arquivos públicos, quem conferiu foi um segundo leitor de XML, que não usa o código do programa.

Em duas sessões, o agente corrigiu os 12 descuidos de um capítulo inventado, com uma nota de rodapé. A pessoa que pediu "o arquivo corrigido" recebeu a cópia limpa; a que pediu "revisa pra mim" recebeu as mudanças marcadas.

## Limites

- Parágrafo que já tem alterações controladas continua fechado. Por isso as correções vão todas de uma vez, a partir do original.
- Só o Word foi testado. LibreOffice e Google Docs não foram.
- Um só arquivo foi aberto no Word de verdade.
- A marca mostra o que mudou, não que a mudança é boa.

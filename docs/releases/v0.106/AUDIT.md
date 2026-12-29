# Auditoria da v0.106

## O que muda

- `docx comment doc.docx notas.json --out comentado.docx` põe comentários em cima das palavras citadas: `{"p12": [["palavras como estão", "o comentário"]]}`. Uma frase sozinha vale para o parágrafo inteiro.
- `docx apply` aceita `--comments notas.json`: as correções e as dúvidas saem na mesma cópia, com ou sem controle de alterações.
- `docx check` confere uma cópia comentada: tirados os comentários novos, o resto tem de ser igual.
- Parágrafo que não aceita correção, com tabulação, imagem ou equação, aceita comentário. Citação, link e campo são tomados inteiros.
- O Word não aceita comentário em nota de rodapé, cabeçalho ou rodapé. O programa recusa e sugere comentar o parágrafo que chama a nota.

## Resultado

| 25 arquivos Word públicos que ninguém tinha aberto | Resultado |
|---|---|
| trechos sorteados | 621 |
| comentários em cima das palavras exatas, segundo o Microsoft Word | 554 de 554 |
| recusados porque o trecho se repete no parágrafo | 67 |
| cópias que o Word abriu sem reparo | 25 de 25 |

**Com o agente, reprovou.** A Skill mandava pôr as dúvidas em comentários. Em duas de quatro sessões, o agente contou a dúvida na resposta e não a pôs na cópia. A Skill ficou como na v0.105. Os comandos existem para quem os chama; por enquanto o agente não é levado a eles.

## Limites

- A conferência mede onde o comentário fica, não se ele é bom.
- Só o Microsoft Word foi usado como leitor. LibreOffice e Google Docs não foram testados.

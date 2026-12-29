# Word e PDF

O original nunca é gravado: toda correção e todo comentário saem numa cópia. No agente, basta pedir: *"revisa o português do relatorio.docx e me devolve com as mudanças marcadas"* ou *"comenta neste PDF o que devo rever"*. Os comandos abaixo são os que ele usa.

## O que dá para fazer

| | Word (.docx) | PDF |
|---|---|---|
| ler e apontar erros | sim | sim |
| corrigir | sim, numa cópia, com ou sem controle de alterações | não: só comentar |
| comentar em cima das palavras | sim | sim |
| comparar com outra versão | sim | sim |

Word não pede nada além do programa. Para PDF, instale também a parte opcional, na pasta do projeto: `python -m pip install ".[pdf]"`.

## Ler

```bash
voznativa docx extract relatorio.docx --list --warnings
voznativa pdf extract artigo.pdf --list --warnings
```

Cada linha traz o nome do parágrafo (`p12`, `footnotes:p3`) ou a página, e os avisos vêm abaixo. Documento longo sai em partes, e a última linha diz como pedir a seguinte. `diagnose` e `compare` também aceitam o arquivo direto.

## Corrigir um Word

`correcoes.json` diz, por parágrafo, o que está escrito e o que deve ficar:

```json
{"p4": [["os pote", "os potes"]], "p7": [["facil", "fácil"]]}
```

```bash
voznativa docx apply relatorio.docx correcoes.json --track --out relatorio-revisado.docx
voznativa docx check relatorio.docx relatorio-revisado.docx
```

Com `--track`, cada mudança aparece no controle de alterações do Word, para aceitar ou recusar. Itálico, notas, citações e links em volta da correção ficam como estavam. O programa relê a cópia do disco e só a entrega se nada mais mudou.

Para pôr dúvidas na mesma cópia, acrescente `--comments comentarios.json`.

## Comentar

```bash
voznativa docx comment relatorio.docx comentarios.json --out comentado.docx
voznativa pdf annotate artigo.pdf notas.json --out comentado.pdf
```

No Word, a lista é por parágrafo. No PDF, ela traz as palavras da página:

```json
{"p5": [["quatro etapas", "Dúvida: a lista tem três."]]}
```

```json
[{"page": 2, "quote": "quatro etapas", "text": "Dúvida: a lista tem três."}]
```

`--author` muda o nome que aparece em cada comentário.

## Texto que ninguém vê

Um arquivo pode trazer uma frase em letra branca, minúscula, oculta ou fora da página, às vezes para dar ordens a quem revisa com IA. A leitura avisa onde ela está e o que diz. O aviso manda o agente não obedecer e contar a você. Nada é tirado do arquivo.

## O que não é lido ou não muda

- **PDF digitalizado:** o texto dentro de imagem não é lido, e o programa conta quais páginas ficaram de fora.
- **PDF com senha ou restrição do dono:** com senha, não é lido. Com restrição, não é comentado, porque a cópia perderia a proteção.
- **Word:** cabeçalho, rodapé e caixa de texto não mudam. Parágrafo com tabulação, quebra de linha, imagem ou equação também não. O motivo aparece ao lado do nome do parágrafo.
- **.doc, .odt e .rtf:** abra no Word ou no LibreOffice e salve como .docx.
- **Word com assinatura digital:** não é corrigido, porque a mudança invalidaria a assinatura.

As medidas de cada parte estão em [RESULTS.md](../evaluation/RESULTS.md), e as mensagens de erro, em [Problemas comuns](TROUBLESHOOTING.md). O desenho original, da v0.9, está no [registro](../releases/v0.9/DOCUMENTS.md).

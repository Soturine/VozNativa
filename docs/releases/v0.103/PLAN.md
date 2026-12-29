# v0.103: ler o Word e o PDF direto

## Por que esta rodada

Nas duas sessões da [v0.102](../v0.102/PLAN.md#com-o-agente), o agente **digitou o capítulo inteiro de novo** em dois arquivos de texto só para poder comparar o original com a cópia. `diagnose` e `compare` só liam `.txt`. Num capítulo de cinco parágrafos isso custa pouco; numa tese, custa muito e pode criar um descuido que não é do autor.

## O que muda

| Antes | Agora |
|---|---|
| `diagnose tese.docx` dava erro | lê o corpo, as notas, o cabeçalho e o rodapé; cada aviso diz o parágrafo e a posição |
| `compare original.docx copia.docx` dava erro | compara os dois arquivos |
| o mesmo com `.pdf` | lê a camada de texto; cada aviso diz a página |
| só o PDF tinha saída em texto | também `docx extract --text texto.txt` |

O que não foi lido, como imagem, comentário ou página sem texto, aparece em `source.not_read`. Os outros comandos continuam só com texto, e o erro diz como tirar o texto do arquivo.

## Conferência

1. **Mesmos avisos.** Nos 40 arquivos da v0.99 e nos novos da [v0.101](../v0.101/PLAN.md), `diagnose` no arquivo dá os mesmos avisos que no texto tirado dele.
2. **Lugar certo.** Em cada aviso, o parágrafo e a posição levam à palavra apontada, conferido em `docx extract`.
3. **Comparação.** Em cada arquivo, uma cópia com uma palavra negada a mais ("não") num parágrafo sorteado com semente 103: `compare` nos dois `.docx` dá a mesma resposta que nos dois textos.
4. **Agente.** Duas sessões com os mesmos pedidos e o mesmo capítulo da v0.102: nenhuma redigita o texto, e as 12 correções continuam saindo.

### Critérios

- 1, 2 e 3: nenhuma diferença, nenhum erro não tratado.
- 4: nenhuma das duas escreve um arquivo com o texto do capítulo; 12 de 12 correções nas duas.
- A suíte inteira passa.

Se o 4 falhar só na redigitação, os comandos saem e o texto da Skill é dito como não provado.

## O que isso não prova

- Que o PDF é lido inteiro: tabela, figura e página escaneada ficam de fora, e o relatório diz.
- Que o agente lê melhor. Mostra só que ele não precisa mais digitar o documento.

## Resultado

**Passou.**

| Critério | Resultado |
|---|---|
| 1. Mesmos avisos | 69 arquivos, 112 avisos, nenhuma diferença |
| 2. Lugar certo | os 112 levam à palavra apontada |
| 3. Comparação | 68 cópias com um "não" a mais: a resposta é a mesma nos dois formatos, e o "não" foi visto nas 68 |
| 4. Agente | nenhuma das duas sessões redigitou o capítulo; 12 de 12 correções nas duas |
| 5. Suíte | passa |

As duas sessões escreveram 5.473 tokens, contra 7.879 na v0.102, com os mesmos pedidos. São só duas sessões de cada lado, e isso não mede taxa.

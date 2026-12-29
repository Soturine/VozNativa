# v0.99: corrigir em Word o parágrafo que tem itálico, nota ou citação

## Por que esta rodada

Até a v0.98, a cópia corrigida de um arquivo Word só mudava parágrafo **sem nenhuma formatação interna**. Uma palavra em itálico, uma nota de rodapé ou uma citação do Zotero bastavam para o parágrafo ficar protegido por inteiro.

Num trabalho acadêmico isso é quase tudo. Em dois documentos reais, medidos só em totais, 20% das palavras do corpo podiam ser corrigidas.

## O que muda

| Antes | Agora |
|---|---|
| parágrafo com itálico, link, nota ou campo não muda | muda só o que foi corrigido, no lugar onde já estava |
| `editable: false` e o motivo | também `in_place: true` e `fixed`, a lista do que não pode mudar |
| `rewrite` não via esses parágrafos | vê; o que não couber fica como estava e aparece em `kept_original` |

**O que continua intocável:** o texto de um link, a citação posta por um gerenciador de referências, a chamada da nota, o marcador, o comentário. Uma mudança que encosta num deles é recusada, com o trecho no aviso. Também é recusada a que juntaria dois formatos numa palavra só.

**A prova** é o esqueleto do parágrafo, isto é, o XML sem o texto livre. Ele tem de ser igual, byte a byte, antes e depois.

**Continuam fechados:** parágrafo com tabulação, quebra de linha, imagem, equação, alteração controlada ou caixa de texto. Neles, o texto que o programa lê não é tudo o que o parágrafo tem.

Nos mesmos dois documentos, passam a ser corrigíveis 97% das palavras.

## Conferência

1. **Sorteio.** 3.000 parágrafos montados ao acaso, com mudanças ao acaso. Cada mudança é recusada ou dá exatamente o texto pedido com o mesmo esqueleto. É um teste da suíte.
2. **Word.** O Word escreve um parágrafo com itálico, nota, link e campo; o programa corrige duas palavras; o Word abre a cópia sem reparo e diz o que vê (`scripts/v099_word_check.py`).
3. **Arquivos de outras pessoas.** Documentos `.docx` públicos do Zenodo, em português, com licença CC BY, na ordem em que a busca os dá, até 40 que abram. Nenhum foi aberto até a data deste commit. Em cada parágrafo de 8 palavras ou mais que aceite correção no lugar, troco uma letra de uma palavra sorteada (semente 99). Conto quantos são entregues, quantos são recusados e quantos passam na conferência do arquivo.

### Critérios

1. Sorteio: nenhum caso errado.
2. Word: abre sem reparo, com o texto planejado e o resto igual.
3. Arquivos públicos: **nenhuma** cópia entregue com algo além da palavra trocada; no máximo **5%** de recusas; nenhum erro não tratado.
4. A suíte inteira passa.

Se o critério 1, 2 ou 3 falhar com cópia estragada, a mudança não sai.

## O que isso não prova

- Trocar uma letra é a correção mais simples. Reescrever a frase toda em volta de uma citação vai ser recusado mais vezes.
- O texto do Zenodo mostra arquivos de muitos programas, mas não todos.

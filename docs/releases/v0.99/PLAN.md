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

## Resultado

**Passou nos quatro critérios.**

| Critério | Resultado |
|---|---|
| 1. Sorteio | 3.000 parágrafos, nenhum caso errado |
| 2. Word | o Word 16 abriu a cópia sem reparo, com as duas palavras corrigidas e o resto igual |
| 3. Arquivos públicos | 40 arquivos; 1.198 de 1.208 mudanças entregues, nenhuma com algo além da palavra trocada; 10 recusas (0,8%); nenhum erro |
| 4. Suíte | passa |

**As 10 recusas** eram todas de uma letra dentro do endereço de um link, que não deve mudar mesmo.

**Conferido por fora.** O número de erros vinha da própria ferramenta. Um segundo programa, que não usa a conferência dela, comparou os arquivos com outro sorteio: nos 31 que têm parágrafo com formatação, 1.198 edições mudaram 1.198 letras, o XML sem o texto ficou igual e nenhuma outra parte do arquivo mudou.

**Quanto do texto pode ser corrigido**, em palavras de parágrafos com 8 ou mais:

| | Antes | Agora |
|---|---:|---:|
| 40 arquivos do Zenodo | 159.441 de 216.475 (74%) | 210.150 (97%) |
| dois trabalhos acadêmicos com muitas notas e citações | 20% | 97% |

O ganho depende do documento. Em texto quase sem formatação ele é pequeno.

**Poucos arquivos públicos têm citação de gerenciador.** Só 2 dos 40 têm algum campo. A prova com citações do Zotero e parecidos vem do sorteio, do arquivo feito no Word e dos dois trabalhos acadêmicos, em que 59 de 59 correções de uma palavra foram entregues e conferidas.

### Revisão depois da conferência

**Defeito achado e corrigido.** A bibliografia do Zotero e o sumário são um campo só, que começa num parágrafo e termina em outro. Os parágrafos do meio não têm marca nenhuma, e o programa os corrigia, já antes da v0.99. O Zotero ou o Word escreve esse texto de novo ao atualizar, e a correção se perderia sem aviso. Agora eles ficam fechados, com o motivo `text made by a field`. As medidas acima foram refeitas com o código final e não mudaram.

**Mudanças maiores**, fora dos critérios, nos mesmos 40 arquivos (1.005 parágrafos em cada linha):

| Mudança | Recusadas | Erradas |
|---|---:|---:|
| apagar uma palavra | 0 | 0 |
| pôr quatro palavras | 0 | 0 |
| trocar quatro palavras seguidas | 88 (9%) | 0 |
| trocar dez palavras seguidas | 284 (28%) | 0 |

Toda recusa foi por atravessar dois formatos. Nesses casos a frase fica como estava, e o relatório diz qual.

### Com o agente

Duas sessões, só para ver se o texto novo da Skill basta. O capítulo foi inventado: itálico, nota, duas citações e bibliografia do Zotero, com 10 descuidos. Nas duas, o agente corrigiu os 10, entregou um arquivo novo que passa na conferência e deixou as citações como estavam. O título com descuido na bibliografia automática ficou no lugar, e a pessoa foi avisada para corrigir na fonte. Duas sessões não medem taxa.

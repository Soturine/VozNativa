# v0.102: controle de alterações do Word

## Por que esta rodada

A cópia corrigida em Word trazia o texto novo sem mostrar o que mudou. Para conferir, a pessoa precisava ler o relatório ao lado ou usar o "comparar documentos". Quem revisa trabalho dos outros não trabalha assim: marca a mudança, e o autor aceita ou recusa.

## O que muda

| Antes | Agora |
|---|---|
| cópia com o texto já trocado | com `--track`, cada mudança é uma alteração controlada, para aceitar ou recusar no Word |
| nada dizia quem mudou | `--author "Nome"` aparece ao lado de cada mudança; sem ele, aparece "VozNativa" |

Vale para o corpo e para as notas, em `docx apply` e em `rewrite --docx-out`. Sem `--track`, a cópia sai como antes.

**A prova.** Antes de entregar, o programa confere os dois lados: aceitar tudo tem de dar a mesma cópia que sairia sem `--track`, e recusar tudo tem de dar o original, com cada palavra no seu formato e cada nota, link e citação no lugar. `docx check` faz a segunda conferência em qualquer cópia marcada.

**Limite.** Um parágrafo que já tem alterações controladas continua fechado. Por isso as mudanças têm de ir todas de uma vez, a partir do original.

## Conferência

1. **Sorteio.** 5.000 parágrafos montados ao acaso, com mudanças ao acaso. É um teste da suíte.
2. **Word.** O Word abre a cópia marcada sem reparo, conta as mudanças, aceita todas e, noutra abertura, recusa todas (`scripts/v102_word_check.py`).
3. **Arquivos de outras pessoas.** Os documentos novos da [v0.101](../v0.101/PLAN.md), que ninguém abriu até a data deste commit. As mesmas mudanças de lá, agora marcadas, e também nos parágrafos sem formatação: uma letra em cada parágrafo e nota, e dez palavras seguidas em cada parágrafo (`scripts/experiments/v102_word_track.py`, semente 102). A conferência dos dois lados é refeita por um segundo leitor de XML, que não usa o código do programa. Ele só ignora duas marcas que o Word refaz sozinho: onde o corretor ortográfico parou e onde a página acabou.

### Critérios

1. Sorteio: nenhum caso errado.
2. Word: aceitar dá o texto planejado, recusar dá o original, e o número de marcas é o esperado.
3. Arquivos públicos: **nenhuma** cópia em que aceitar ou recusar dê outra coisa; no máximo **1%** das mudanças que caberiam sem `--track` deixam de caber com ele; nenhum erro não tratado.
4. Sem `--track`, a cópia é igual, byte a byte, à da v0.101.
5. A suíte inteira passa.

Se 1, 2, 4 ou a primeira parte do 3 falhar, a mudança não sai.

## O que isso não prova

- Que o LibreOffice e o Google Docs mostram as marcas do mesmo jeito. O formato é o padrão do Word, mas só o Word foi testado.
- Que a mudança marcada é boa. Quem decide é a pessoa, e agora ela pode decidir uma a uma.

## Resultado

**Passou.**

| Critério | Resultado |
|---|---|
| 1. Sorteio | 5.000 parágrafos, nenhum caso errado |
| 2. Word | o Word 16 contou as 6 marcas esperadas; aceitar deu o texto corrigido, recusar deu o original |
| 3. Arquivos públicos | 30 arquivos, 5.167 mudanças marcadas; nenhuma cópia errada, nenhuma mudança recusada por causa das marcas, nenhum erro |
| 4. Sem `--track` | igual à v0.101 nos 30 arquivos |
| 5. Suíte | passa |

**Um erro meu na medida.** Na primeira conta, 1 dos 30 arquivos apareceu como errado. Ele já trazia alterações controladas do próprio autor, e o leitor da conferência as aceitava junto com as do programa. O arquivo entregue estava certo: as marcas antigas continuavam lá. O leitor passou a olhar só as marcas novas, e a conta foi refeita. O programa não mudou.

## Com o agente

Duas sessões com a Skill nova, só para ver se o texto dela basta. O capítulo foi inventado, com 12 descuidos: 9 no corpo e 3 numa nota de rodapé com itálico. As duas corrigiram os 12 e não tocaram nas citações nem na bibliografia automática. Quem pediu "o arquivo Word corrigido" recebeu a cópia limpa; quem pediu "revisa pra mim" recebeu as mudanças marcadas. Duas sessões não medem taxa.

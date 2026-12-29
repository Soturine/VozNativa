# v0.101: corrigir também a nota de rodapé, em Word

## Por que esta rodada

A v0.99 abriu para correção o parágrafo com itálico, nota ou citação. A **nota em si** continuou fechada: o programa lia o texto dela, apontava o descuido e não mudava nada. Num trabalho acadêmico, a nota é texto do autor como qualquer outro.

A outra sobra da v0.99 era a frase reescrita. Trocar dez palavras seguidas foi recusado em 28% dos parágrafos com formatação, quase sempre porque a troca passava por uma palavra em itálico.

## O que muda

| Antes | Agora |
|---|---|
| nota de rodapé e nota de fim: só leitura | corrigidas na cópia, com o mesmo cuidado do corpo |
| a frase nova não podia passar por cima de uma palavra em itálico | pode, se a palavra em itálico sai inteira; o relatório diz o que perdeu o formato (`format_dropped`) |
| parágrafo recuado com a tecla Tab: fechado | corrigido; a tabulação fica antes do texto. No meio do texto, ela continua fechando o parágrafo |
| formato que só vale para árabe e hebraico contava como diferença | não conta, porque ninguém o vê num texto em português |

**O que continua fechado:** cabeçalho, rodapé da página e comentário. O número da nota e a chamada dela no texto não mudam. Uma frase nova que passaria por cima da chamada de uma nota é recusada, porque não há como saber onde a chamada deve ficar.

**Acrescentado depois do primeiro commit deste plano, e antes de qualquer medida nos arquivos novos:** o recuo com Tab. Nos 40 arquivos da v0.99, ele era 6.168 das 6.523 palavras que ainda ficavam fechadas.

## Conferência

1. **Sorteio.** Parágrafos e notas montados ao acaso, com mudanças ao acaso. É um teste da suíte.
2. **Word.** O Word escreve o parágrafo e a nota; o programa corrige os dois; o Word abre a cópia sem reparo e diz o que vê (`scripts/v099_word_check.py`).
3. **Arquivos de outras pessoas.** Documentos `.docx` públicos do Zenodo, em português, com licença CC BY, na ordem em que a busca os dá, sem os 40 da v0.99, até 30 que tenham ao menos uma nota de cinco palavras (`scripts/v101_build_word_notes.py`). Nenhum foi aberto até a data deste commit. Semente 101 (`scripts/experiments/v101_word_notes.py`).
   - **Nota:** em cada nota que aceite correção e tenha uma palavra de cinco letras fora de link e citação, troco uma letra.
   - **Frase:** em cada parágrafo com formatação e espaço para isso, troco dez palavras seguidas por outras doze.

Um arquivo está certo quando todo parágrafo e toda nota têm o texto esperado, o XML sem o texto das notas continua igual e nenhuma outra parte do arquivo muda.

### Critérios

1. Sorteio: nenhum caso errado.
2. Word: abre sem reparo, com o texto planejado e o resto igual.
3. Notas dos arquivos públicos: **nenhuma** cópia errada, no máximo **5%** de recusas, nenhum erro não tratado.
4. Notas abertas à correção: pelo menos **80%** das palavras das notas.
5. Frases trocadas: **nenhuma** cópia errada e menos recusas do que na v0.99 nos mesmos parágrafos.
6. A suíte inteira passa.

Se houver cópia estragada em 1, 2, 3 ou 5, a mudança não sai. Se falhar só o 4 ou a parte das recusas, sai com o número dito como está.

## O que isso não prova

- Que a frase nova fica melhor sem o itálico. O programa só avisa que ele saiu; quem decide é a pessoa.
- Outros programas que gravam `.docx` de outro jeito.

## Resultado da primeira medida

29 arquivos novos, com 1.963 palavras em notas. O plano pedia 30, mas a busca mudou de página durante a coleta e um arquivo entrou duas vezes. A repetição saiu da lista, e as contas abaixo foram refeitas com os 29.

| Critério | Resultado |
|---|---|
| 1. Sorteio | nenhum caso errado |
| 2. Word | abriu sem reparo, com o parágrafo e a nota corrigidos |
| 3. Notas | 62 correções tentadas, 62 entregues, nenhum erro do programa; **reprovou em 1 arquivo** |
| 4. Notas abertas | 1.945 de 1.963 palavras (99%) |
| 5. Frases | nenhuma cópia errada; 93 recusas em 552, contra 140 na v0.99 |

**O arquivo reprovado.** O texto e o formato da nota saíram certos, mas o XML sem o texto mudou, e o plano pedia que não mudasse. A nota tinha dois pedaços vizinhos com o mesmo formato, e o programa os juntou num só. Quem abre o arquivo no Word não vê diferença.

**A causa** é anterior a esta versão: um parágrafo sem formatação interna era escrito de novo por inteiro, no corpo também. Agora ele segue a mesma regra dos outros, e só as letras corrigidas mudam.

## Confirmação

Refazer a conta nos mesmos arquivos não prova nada, porque a correção nasceu deles. Os próximos **10** arquivos da mesma busca, com nota de cinco palavras ou mais, que ninguém abriu até este commit (`scripts/v101_build_word_notes.py second`). Mesmos critérios 3, 4 e 5 e a mesma semente. Se houver uma cópia errada, a mudança não sai.

## Resultado da confirmação

**Passou.** 10 arquivos, com 546 palavras em notas, todas abertas à correção. 22 notas corrigidas de 22, nenhuma cópia errada. Nas frases, nenhuma cópia errada e 57 recusas em 239, contra 65 na v0.99.

Nos 39 arquivos juntos, 99,4% das palavras do corpo e das notas podem ser corrigidas. Na v0.99 eram 98,1%.

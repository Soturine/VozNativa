# v0.83: o resumo certo que o programa reprovava

O `compare` avisa quando um resumo diz o que o original não diz. O problema é a frequência com que ele reprova resumo certo: em **298 de 779** resumos corretos (38%), escritos por um modelo a partir de reportagens e artigos públicos. Quem recebe uma reprovação injusta conserta o que estava certo ou deixa de ler o aviso.

## O que causava as reprovações

Li as reprovações desses 779, que daqui em diante são conjunto de desenvolvimento. Cada linha é uma mudança, na ordem em que entrou.

| Causa | Reprovados depois |
|---|---|
| ponto de partida (v0.80) | 298 |
| rótulo em negrito no começo do item ("**Prazo:**") lido como nome novo | 272 |
| "hoje" no lugar de "atualmente", "o caso" lido como condição, "a prova" como certeza | 247 |
| "não" em frase dita de outro jeito, que a conta de palavras não sabe situar: passa a ser pergunta para quem lê | 222 |
| data montada com o cabeçalho da notícia ("SALVADOR, 12 de maio" e "na terça"); "uma centena", "uma década" | 188 |
| o mesmo nome em outra forma ("LDOs", perfil de rede social, grafia com uma letra de diferença) | 183 |
| "por isso" e "porque" em frase dita de outro jeito: também passa a ser pergunta. Causa que vira "apesar de" continua reprovando | 171 |
| dia da semana que sai da data do cabeçalho ("ontem (18)", numa notícia do dia 19, é quinta-feira); "hoje" como estado atual ("hoje está em 67 países") | 155 |
| a data do cabeçalho deixada de fora, como um título; a data por extenso no lugar do "hoje" da notícia | **148** |

## A regra que continua

O programa ainda reprova quando a frase é **a mesma, menos o "não"**, e quando entra um número, uma data ou um nome que o original não tem. O que muda é o caso em que a frase foi reescrita: ele mostra as duas frases lado a lado, em "Decida primeiro", e quem lê decide.

## Conferência

Textos: os 773 resumos certos de `v080-conf2`, de outro sorteio. A v0.80 usou esse conjunto, mas nenhuma reprovação dele foi lida para esta versão. A versão de comparação é a v0.80, a última publicada.

Erros feitos por modelo: as afirmações viradas que já existem nesse conjunto (negação e certeza) e até 200 causas que o original não dá, pedidas agora. Entram nas sessões os que a v0.80 reprova e esta versão não. Leio cada um antes de abrir as respostas: sai o "erro" que não é erro, e o "certo" que tem erro.

### Critérios, fixados antes de medir

1. Resumos certos reprovados: pelo menos **25%** a menos que na v0.80.
2. Erros plantados, um por vez (dia e mês trocados, dia da semana virando "hoje", quantidade virando "uma centena" ou "uma década", nome com uma letra trocada, "não", "talvez", "pode/deve", causa virada): **nenhum** que a v0.80 aponta fica em silêncio nesta versão, salvo o que eu ler e não for erro.
3. O agente, com a página nova, entrega no máximo **1** erro a mais que com a página antiga, e conserta pelo menos **90%**.
4. Nos resumos certos, o agente muda **menos** frases com a página nova.
5. Sem pedido de corte, os relatórios são idênticos aos da v0.80, salvo onde a mudança é a pretendida. Leio cada diferença.
6. Tempo do `compare`: no máximo **5%** a mais.
7. A suíte inteira passa.

Se o critério 3 reprovar, "por isso" e "não" em frase reescrita voltam a reprovar o resumo, e só as causas de leitura errada (negrito, "hoje", datas, nomes) entram na versão.

## Resultado: passou

| critério | limite | medido |
|---|---|---|
| 1. resumos certos reprovados | 25% a menos | **273 → 133 de 773** (51% a menos) |
| 2. erros plantados que deixam de ter aviso | nenhum | nenhum, em 7.828 que a v0.80 aponta |
| 3. erros que o agente entrega, em 153 resumos com um erro | no máximo 1 a mais que com a página antiga; 90% consertados | **1**, contra 3 com a página antiga; 99% consertados |
| 4. frases que o agente muda em 60 resumos certos | menos que com a página antiga | **178**, contra 418 |
| 5. relatórios sem pedido de corte | iguais, salvo o pretendido | 88 de 520 diferentes; li todos, e são os casos da tabela acima |
| 6. tempo do `compare` | até 5% a mais | 1,3% a mais, com e sem corte |
| 7. suíte inteira | passa | passa |

Dos 161 resumos com erro que a v0.80 reprovava e esta versão transforma em pergunta, tirei 8 antes de abrir as respostas, porque o "erro" não era erro. As respostas foram lidas sem saber de que página vinham. O erro que ficou com a página nova: "pode ficar preso por um mês" virou "ficará".

As sessões usaram a página desta versão sem a lista de suspeitas da v0.82, que entrou depois, na junção com a `main`, e foi medida à parte.

## O que isso não prova

São textos de imprensa e ciência, em português do Brasil, com resumos feitos por um modelo. Não mede resumo escrito por gente, nem outro agente além do que respondeu. As causas foram lidas por mim, e não por avaliadores independentes.

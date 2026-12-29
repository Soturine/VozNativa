# v0.85: o código por dentro

Aberta em 29/12/2026. As versões anteriores mudaram o que o programa diz. Esta muda o código, e **nenhum relatório pode mudar.**

## O problema

- A função que aplica as regras de gramática tinha 286 caminhos. Mexer numa regra exigia ler todas.
- Com 100 mil linhas em branco, ou uma "palavra" de 200 mil letras, o `diagnose` e o `plan` passavam de 100 segundos sem responder.
- Comparar um livro levava minutos, e uma única letra grega no texto piorava tudo.
- O `compare` carregava treze módulos de gramática para usar uma lista de palavras.

## O que muda

| Onde | Antes | Agora |
|---|---|---|
| regras de gramática | uma função com 286 caminhos | uma função para cada família de regra; a maior tem 55 |
| `diagnose` | três regras no meio do fluxo | cada regra na sua função |
| busca de nomes no `compare` | uma letra como "β", "µ" ou "ı" fazia cada nome varrer o texto inteiro | um índice que conhece essas letras |
| sequências longas de espaço, linha em branco ou letra | custo quadrático | custo proporcional ao tamanho |
| partida do `compare` | carregava o `diagnose` | só o que usa |
| número com mais de 4.300 algarismos | erro em inglês, sem relatório | comparado como os outros |
| função `seen`, copiada em cinco módulos | cinco cópias | uma |

## Critérios

1. **Nenhum relatório muda**, em `diagnose`, `compare`, `plan` e `route`, comparado byte a byte com a v0.83, a última que mexeu neles.
2. Nada fica mais lento.
3. A suíte inteira passa.

Não houve amostra sorteada nem leitura às cegas: "igual, byte a byte" não depende de quem lê.

## Resultado: passou

| critério | medido |
|---|---|
| 1. `diagnose` igual | 18.152 textos (737 mil palavras), nenhum diferente; entre eles, as 5.992 frases escritas nos testes, que acionam cada regra |
| 1. `compare`, `plan` e `route` iguais | 3.332 relatórios de 1.388 pares, nenhum diferente; mais 27 trechos de 24 mil caracteres, com 565 problemas, nenhum diferente |
| 1. busca de nomes igual à busca simples | 200 mil casos sorteados com as letras difíceis, nenhum diferente |
| 2. `diagnose` por parágrafo | mediana de 2,67 para 2,63 ms; 95% até 13,1 ms, como antes |
| 2. partida do `compare` | mediana de 590 para 422 ms |
| 2. um livro de 98 mil palavras, três trocadas | 85 segundos; a v0.83 foi interrompida aos 12 minutos, sem terminar |
| 3. suíte | passa |

**O que a primeira comparação não viu.** Dividi a função e comparei 21 mil textos publicados: nenhum diferente. Mesmo assim havia um nome perdido na regra de "eles quer", porque texto publicado não tem esse erro e a linha nunca rodou. Por isso as frases dos testes entraram na comparação, e um teste novo procura nome sem definição no pacote inteiro.

## O que isso não prova

Igual nos textos comparados não é igual em todos. As regras continuam certas ou erradas como estavam.

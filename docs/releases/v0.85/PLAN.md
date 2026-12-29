# v0.85: o código por dentro

Aberta em 29/12/2026. As versões anteriores mudaram o que o programa diz. Esta muda o código, e **nenhum relatório pode mudar.**

## O problema

- A função que aplica as regras de gramática tinha 286 caminhos. Mexer numa regra exigia ler todas.
- Um arquivo com 20 mil linhas em branco, ou uma "palavra" de 60 mil letras, travava o `diagnose` e o `plan`.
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

## O que isso não prova

Igual nos textos comparados não é igual em todos. As regras continuam certas ou erradas como estavam.

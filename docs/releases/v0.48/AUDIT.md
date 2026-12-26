# Auditoria da v0.48

**Encerrada sem versão.** O produto continua o da `0.47.0rc1`. A mudança melhorou muito a resposta que a Skill dá à pessoa, mas reprovou duas vezes na conferência, cada vez em um critério e por um texto.

## O defeito continua

Quem pede um e-mail recebe, junto, uma resposta que fala de `review_required`, "gate", "juiz" e nomes de alerta. Isso aconteceu em **91%** e **93%** das respostas nas duas amostras novas.

## O que a mudança fez (segunda tentativa, 72 textos)

| | sem a mudança | com a mudança |
|---|---|---|
| resposta com status ou código de alerta | 50 | 1 |
| resposta com qualquer palavra da ferramenta | 93% | 43% |
| resposta preferida, lida duas vezes às cegas | 9 | 31 |
| entregas que o `compare` ainda reprova | 12 | 16 |

## Por que ficou de fora

O limite era 3 entregas reprovadas a mais, e foram 4. Na primeira tentativa, o limite de 3 textos a mais com erro grave também foi passado por um. Os critérios foram escritos antes e valem.

## Ensinamentos

- **A causa estava na ferramenta, não na instrução.** Quatro redações diferentes da Skill deixaram entre 53% e 70% das respostas com palavras da ferramenta. O agente repete o que acabou de ler, e o que ele lia era um JSON em códigos.
- **Uma frase que tranquiliza vira desculpa.** "Na maioria é efeito da reescrita" fez a Skill descartar todos os pontos de uma vez, inclusive o que importava.
- **A amostra era pequena para o critério.** Em 234 textos, somando desenvolvimento e conferência, cada lado tem 39 entregas reprovadas. Em 72, a diferença entre os dois lados foi de −4 a +4, conforme a rodada. Uma folga de 3 nesse tamanho se decide por sorte.

## Retomada

A v0.49 abre em seguida pelo mesmo defeito, com o código de `10d778f`, três correções vistas na leitura e uma conferência com o dobro de textos, para que o resultado não dependa de um.

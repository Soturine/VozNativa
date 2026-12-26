# Auditoria da v0.46

**Encerrada sem versão.** O produto continua o da `0.45.0rc1`. A mudança que faria o `compare` parar de tratar corte pedido como falha funcionou na maior parte dos casos, mas reprovou duas vezes na conferência. Na segunda, por um texto num critério e por três em outro.

## O defeito continua

Alguém pede um resumo ou um e-mail curto, recebe um texto certo, e o relatório o reprova. Aconteceu em **78 de 167** textos numa amostra e em **54 de 153** na outra. Uma parte são mudanças de verdade. Outra parte são duas coisas falsas:

- "não está na fonte", sobre um número que a fonte traz numa citação, um nome que ela escreve por extenso ou uma data que ela escreve sem o "º";
- cada nome e data deixado de fora vira falha porque apareceu **um** valor novo.

## O que a mudança fez (segunda tentativa, 153 textos)

| | sem a mudança | com a mudança |
|---|---|---|
| textos reprovados | 54 | 44 |
| falhas no total | 714 | 113 |
| alterações plantadas que escapam (619) | — | 0 |

## Por que ficou de fora

O limite era 43 textos, e nenhum que só a nova reprovasse. Três versões da mesma notícia passaram a reprovar por dizerem "os dois", no sentido de "ambos". A causa é uma exigência que pus a mais entre as duas tentativas, para não perder duas trocas plantadas. O critério foi escrito antes e vale.

## Ensinamentos

- **Rigor acrescentado também precisa de texto novo.** Nos 228 textos de desenvolvimento, a exigência a mais não custou nada. Nos novos, custou três.
- **Um nome que "não está na fonte" quase sempre está, de outro jeito.** "SP", "Chile" por "chileno" e "[Cargo]" não são invenção.
- **A versão antiga reprovava certo por acaso.** Parte das trocas plantadas só era vista porque outro valor, sem relação, já reprovava o texto.

## Retomada

A v0.47 abre em seguida pelo mesmo defeito, com o código de `ceb72d5` e uma correção: número por extenso que retoma alguém ("os dois") volta a ser pergunta. Os textos da conferência serão novos, porque os que existiam acabaram.

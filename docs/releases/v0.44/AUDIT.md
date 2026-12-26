# Auditoria da v0.44

**Encerrada sem versão.** O produto continua o da `0.43.0rc1`. A regra que faria o `compare` parar de acusar quem só corrige um engano resolveu o problema, mas reprovou num dos seis critérios, duas vezes.

## O defeito continua

A pessoa corrige "julho de de 2020" ou "infomrou", e o `compare` diz que o sentido mudou. Acontece em **43 de 400** textos em que a edição só conserta enganos.

## O que a regra fez

| | sem a regra | com a regra |
|---|---|---|
| textos com alerta falso (400) | 43 | 1 |
| mudanças de sentido perdidas ao lado de um engano (375) | — | 0 |

## Por que ficou de fora

A regra decide que uma palavra é engano quando duas letras vizinhas estão trocadas e a palavra não existe. Na conferência, 6 das 19 formas que ela tomou por engano não serviam, e o limite era 10%. Cinco eram palavras de outra língua no meio do texto. Nenhuma chegou a apagar um alerta, mas o critério foi escrito antes e vale.

## Dois ensinamentos

- **Texto publicado mede mal uma regra de engano.** Ele já foi revisado: em 1,1 milhão de palavras havia uns 7 enganos desse tipo, e os casos estranhos pesam demais. Páginas de discussão servem, mas a parte sorteada era quase toda de avisos automáticos.
- **"A palavra não está na lista" não prova que ela não existe.** A primeira versão tomava 2.362 formas por engano, e quase todas eram palavras corretas.

## Retomada

A v0.45 abre em seguida pelo mesmo defeito, com duas correções: não decidir dentro de um trecho em outra língua, e comparar também sem cedilha antes de dizer que a palavra não existe.

# Auditoria da v0.45

O `compare` deixou de acusar mudança de sentido em boa parte dos casos em que a edição só corrige um engano. É o defeito que a [v0.44](../v0.44/AUDIT.md) tentou resolver e não conseguiu.

## O que muda para quem usa

| No original | Na candidata | Antes | Agora |
|---|---|---|---|
| "julho de de 2020" | "julho de 2020" | falha crítica: "data que não está na fonte" | sem alerta, e o par aparece no relatório |
| "a diretora infomrou" | "a diretora informou" | alerta: atribuição nova | sem alerta, com o par |
| "as causa do acidente" | "as causas do acidente" | falha crítica: causa removida | sem alerta, com o par |
| "infomrou que não reabre" | "informou que reabre" | alerta | **alerta**: o "não" sumiu |

O relatório lista o que foi tratado como engano em `slip_mended`.

## Resultado

Tudo roda nesta máquina, sem modelo. Plano, critérios e código foram para o repositório antes do sorteio ([PLAN](PLAN.md)).

| | 0.43 | 0.45 |
|---|---|---|
| textos científicos em que só enganos foram corrigidos, com alerta (760) | 47 | **8** |
| mudanças de sentido ao lado de um engano que deixaram de ser pegas (670) | — | **0** |
| palavras tomadas por engano que não serviam (100 lidas) | — | 4 |
| dessas, as que apagaram um alerta | — | 0 |
| tempo de uma comparação comum | 1,17 s | 1,17 s |

O tempo é o de 60 comparações seguidas.

## Por que a primeira tentativa não valeu

O plano dizia que havia 300 textos novos, e havia 137. Neles o resultado foi bom (11 para 1), mas a amostra não chegava ao mínimo que o próprio plano exigia. Refiz com 760 textos de outro gênero, sem mudar o código.

## Limites

- Só três tipos de engano: palavra pequena repetida, plural sem "s" depois de determinante no plural e duas letras vizinhas trocadas. **Letra a mais, a menos ou trocada por outra continua dando alerta**: a lista de palavras não é completa, e uma regra larga leria "remição" como "remoção".
- Os enganos da conferência são plantados, e do tipo que a regra trata. O ganho em textos de pessoas é menor: em 144 sessões reais de correção, no desenvolvimento, as que terminavam com alerta caíram de 27 para 16.
- Dentro de citação, letra trocada continua dando alerta, de propósito.
- Texto com grafia antiga segue a regra da v0.40, não esta.
- Quem leu as formas foi quem escreveu a regra.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

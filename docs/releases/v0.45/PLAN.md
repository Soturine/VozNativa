# Plano da v0.45: corrigir um engano não é mudar o sentido, segunda vez

Aberta em 26/12/2026, logo depois da v0.44, por ordem permanente do mantenedor. É o mesmo defeito: o `compare` acusa mudança de sentido quando a edição só corrige um engano. A [v0.44](../v0.44/AUDIT.md) resolveu os alertas (de 43 para 1 em 400 textos), sem perder nenhuma mudança de sentido, mas reprovou num critério: 6 das 19 palavras que tomou por engano não serviam.

## A regra

Antes de comparar, o `compare` põe no original a forma que está na candidata, em três casos, e mostra os pares em `slip_mended` (info):

1. palavra pequena repetida em seguida ("de de"), de lista fechada;
2. substantivo sem o "s" que o determinante no plural pede ("as causa" → "as causas"), com o mesmo determinante nos dois textos;
3. duas letras vizinhas trocadas ("infomrou"), se a palavra não existe, não tem parente conhecido e só há uma palavra real a uma letra de distância.

Citação, termo protegido, código, endereço e nome próprio continuam dando alerta.

## O que muda em relação à v0.44

Só no caso 3, e só para tirar o que reprovou:

- **Outra língua.** Não decide se, entre as quatro palavras de cada lado, há uma palavrinha de inglês, espanhol, francês ou italiano que o português não tem ("the", "los", "della"), ou se metade delas é desconhecida.
- **Cedilha.** "opcao" é "opção" escrita sem acentos, não engano de "opaco".

Nas quatro listas lidas na v0.44, isso tirou "proceed", "troops", "cuales", "unclear", "letters", "reveal", "grief", "barriera", "criticarme" e "opcao". Perdeu um engano de verdade ("webstie", numa frase em inglês).

**Em texto novo de desenvolvimento**, 1,9 milhão de palavras das páginas de discussão da Wikipédia em português, a regra tomou 149 formas por engano. Li todas: 4 não servem ("cinetes", "geocentrismo", "biogência", "abiogência"). Ela apagou 20 alertas, todos sobre enganos de verdade.

## Conferência

Sorteada depois deste commit, com `scripts/experiments/v044_mended_slips.py`:

- **A e B:** 300 textos da metade reservada que não entraram em nenhuma conferência da v0.42 à v0.44. São 300, e não 400, porque é o que sobra. A: só enganos corrigidos. B: enganos corrigidos **e** uma mudança de sentido.
- **C:** as 2 milhões de palavras seguintes das páginas de discussão, que ninguém leu para esta regra (depois das primeiras 3,5 milhões). Leio 100 formas sorteadas, ou todas se forem menos.

### Critérios

1. Em A, textos com alerta: no máximo **um terço** da antiga. Se a antiga tiver menos de 20, não há o que provar, e reprova.
2. Em A, texto com alerta só na nova: **nenhum**.
3. Em B, mudança que a antiga pega no texto sem enganos e a nova deixa passar ao lado de um engano: **nenhuma**.
4. Mudança sozinha, sem engano: alertas **iguais** nas duas versões.
5. Em C: no máximo **10%** das formas lidas não são engano daquela palavra, e **nenhuma** dessas apaga um alerta. Se C tiver menos de 50 formas, não há o que provar, e reprova.
6. Comparação comum, sem engano: no máximo **15%** mais lenta, pelo melhor tempo de cinco rodadas alternadas.

Se um critério falhar, a regra sai ou tem uma segunda tentativa, com textos novos.

## O que isso não prova

- Os enganos de A e B são plantados, e o de digitação é sempre troca de letras vizinhas, o tipo que a regra trata. Letra a mais, a menos ou trocada por outra continua dando alerta.
- C mede se a regra acerta quando decide, não quantos enganos ela deixa passar.
- Quem lê as formas é quem escreveu a regra.

## Primeira tentativa (`9f9b5a5`): sem amostra para o critério 1

O plano dizia que sobravam 300 textos. **Não conferi antes de escrever, e sobravam 137.** Neles a versão antiga dá alerta em 11, abaixo do mínimo de 20, e pelo próprio plano isso reprova.

| critério | antiga | nova | limite | |
|---|---|---|---|---|
| 1. textos com alerta (137) | 11 | 1 | ≤ um terço, com 20 ou mais na antiga | **reprovou**: não há o que provar |
| 2. alerta só na nova | — | 0 | 0 | passou |
| 3. mudanças de sentido perdidas (124) | — | 0 | 0 | passou |
| 4. mudança sozinha com alerta diferente | — | 0 | 0 | passou |
| 5. formas que não servem (100 lidas de 101) | — | 4 | ≤ 10% | passou |
| 5. delas, as que apagam alerta | — | 0 | 0 | passou |
| 6. tempo, melhor de cinco | 1,17 s | 1,17 s | ≤ 15% a mais | passou |

As quatro formas: "caliber", "troops" e "letters", em inglês, e "caolho", que falta na lista.

## Segunda e última tentativa

**O código é o mesmo.** Muda a amostra de A e B: todos os textos científicos da metade reservada que não entraram na v0.42 nem na v0.43. São 760, contados desta vez. É um gênero que a regra não viu nessa conferência, e mais difícil para ela: em 400 textos científicos de desenvolvimento, os alertas foram de 27 para 5.

Os critérios 1 a 4 são os mesmos. Os critérios 5 e 6 não são refeitos: valem os da primeira, porque o código não mudou. Se reprovar, a regra sai.

### Resultado da segunda tentativa: passou

| critério | antiga | nova (`9f9b5a5`) | limite | |
|---|---|---|---|---|
| 1. textos com alerta (760) | 47 | **8** | ≤ 15 | passou |
| 2. alerta só na nova | — | 0 | 0 | passou |
| 3. mudanças de sentido perdidas (670) | — | 0 | 0 | passou |
| 4. mudança sozinha com alerta diferente | — | 0 | 0 | passou |
| 5 e 6 | | | | valem os da primeira: passaram |

Dos oito que sobraram, cinco são `role_or_order_swapped`, alerta de que as mesmas palavras trocaram de lado.

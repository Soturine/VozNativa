# Plano da v0.44: corrigir um engano não é mudar o sentido

Aberta em 26/12/2026, logo depois da v0.43, por ordem permanente do mantenedor. Alvo: o achado que ficou na [auditoria da v0.43](../v0.43/AUDIT.md#achado-para-a-próxima).

## O que se viu antes de mudar

A pessoa pede para corrigir o texto, a Skill corrige, e o `compare` acusa mudança de sentido. Exemplo: o original diz "julho **de de** 2020". A repetição faz a data não ser lida; no texto corrigido ela aparece, e isso conta como data nova. Com "**infomrou**" → "informou" acontece o mesmo: a palavra certa é marcador de atribuição, a errada não era nada.

Medido em textos públicos de desenvolvimento, em que a edição só conserta enganos plantados fora de citação: **44 de 400** recebem alerta. Em 144 sessões reais de correção da v0.43, 27 terminaram com alerta.

## O que muda

Antes de comparar, o `compare` troca no original o engano pela forma que está na candidata, e só então confere. É o mesmo mecanismo que a v0.40 usa para grafia antiga. Vale em dois casos:

1. **palavra pequena repetida em seguida** ("de de", "o o"), de uma lista fechada de artigos, preposições e contrações. "Muito muito" e "não não" ficam de fora;
2. **duas letras vizinhas trocadas** ("infomrou"), se a palavra não existe na contagem, não tem parente conhecido com o mesmo radical e só há uma palavra real a uma letra de distância.

Citação, termo protegido, código, endereço e nome próprio não entram: ali letra trocada continua dando alerta. O que foi tratado como engano aparece no relatório, em `slip_mended` (info), com os pares.

### A regra larga foi rejeitada no desenvolvimento

A primeira versão aceitava qualquer palavra desconhecida a uma letra de uma conhecida. Em 1,1 milhão de palavras publicadas, tomou 2.362 formas por engano, quase todas corretas, porque a lista não tem todas as palavras do português: "adsorvida" virava "absorvida", "remição" virava "remoção", "treplicou" virava "triplicou". Em 48 casos isso apagaria um alerta. A regra estreita toma 19 formas e apaga um, "anulamente" → "anualmente", que é engano mesmo.

No desenvolvimento, com a regra estreita: 3 de 400 com alerta (antes 44), 17 de 144 sessões reais (antes 27), e nenhuma de 369 mudanças de sentido postas ao lado dos enganos deixou de ser pega.

## Conferência

Textos da metade reservada, sorteados depois deste commit com `scripts/experiments/v044_mended_slips.py`, sem os que entraram nas conferências da v0.42 e da v0.43. Tudo roda nesta máquina, sem modelo, na `0.43.0rc1` e na nova.

- **A.** 400 textos com enganos plantados fora de citação, corrigidos sem outra mudança.
- **B.** Os mesmos, com a correção **e** uma mudança de sentido (tirar "não", "pode" → "deve", um número mais um, "todos os" → "alguns", "antes" → "depois"...).
- **C.** Todas as palavras publicadas da metade reservada que a regra tomaria por engano, lidas uma a uma.

### Critérios

1. Em A, textos com alerta: no máximo **um terço** da antiga. Se a antiga tiver menos de 20, não há o que provar, e reprova.
2. Em A, texto com alerta só na nova: **nenhum**.
3. Em B, mudança que a antiga pega no texto sem enganos e a nova deixa passar ao lado de um engano: **nenhuma**.
4. Texto sem engano nenhum (a mudança sozinha): alertas **iguais** nas duas versões.
5. Em C, formas que não são engano: no máximo **um terço**; e **nenhuma** delas apaga um alerta.
6. Comparação comum, sem engano: no máximo **15%** mais lenta.

Se um critério falhar, a regra sai ou tem uma segunda tentativa, com textos novos.

O que isso não prova: o engano de digitação plantado é sempre troca de letras vizinhas, justamente o tipo que a regra trata. Letra a mais, a menos ou trocada por outra continua dando alerta. A conferência mede o alvo da regra, não todos os enganos que as pessoas cometem.

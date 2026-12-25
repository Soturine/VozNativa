# Auditoria da v0.30

A rodada tinha um alvo: o PROOFREAD deixar de apagar a palavra repetida que é do texto. **A mudança foi reprovada e não entrou.** O código é o mesmo da `0.29.0rc1`, por isso não há tag nem pre-release desta rodada.

O [plano](PLAN.md) foi escrito antes da correção. As 1.184 correções que o código congelado faz na metade de conferência foram lidas e registradas ([LABELS.json](../../../evals/v030/LABELS.json)) antes de rodar o código novo. A evidência bruta fica em `../v012-integral-evidence/v030-*`, com selo de hashes.

## Conferência

77.306 páginas nunca lidas, uma vez, código congelado (`55dc06b`) contra o novo (`63ed208`):

| Critério | Wikinotícias | Wikisource | Wikipédia | Total | Resultado |
|---|---|---|---|---|---|
| 1. repetições do texto poupadas (mínimo 90%) | 0 de 5 | 106 de 170 (62,4%) | 189 de 218 (86,7%) | 295 de 393 (75,1%) | **reprovado** |
| 2. deslizes que continuam corrigidos (mínimo 97%) | 172 de 174 (98,9%) | 72 de 76 (94,7%) | 532 de 541 (98,3%) | 776 de 791 (98,1%) | cumprido no total |
| 3. correções feitas que estragam texto certo (máximo 2%) | 5 de 177 (2,8%) | 64 de 136 (47,1%) | 29 de 561 (5,2%) | 98 de 874 (11,2%) | **reprovado** |
| 4. correções que não existiam antes (nenhuma) | 0 | 0 | 0 | 0 | cumprido |
| 5. conjuntos já lidos | — | — | — | — | NOT_RUN: a decisão já estava tomada |

Critério que falha retira a mudança. A regra saiu em `2b31fa4`, sem ajuste.

## O que o código publicado faz

A leitura mede também a versão no ar, e o número importa mais que a regra reprovada:

| | Correções sozinhas de palavra repetida | Estragam texto certo |
|---|---|---|
| Wikinotícias | 179 | 5 (2,8%) |
| Wikipédia | 759 | 218 (28,7%) |
| Wikisource | 246 | 170 (69,1%) |
| Total | 1.184 | 393 (33,2%) |

São repetições encontradas em texto já publicado e revisto, em que o deslize é raro. Num rascunho a proporção de deslizes é maior. Os números não valem como taxa de erro do PROOFREAD em uso comum.

## Por que falhou

A regra poupou todas as subespécies ("Morpho aega aega"). As 98 perdidas são quase todas de quatro tipos que ela não conhece:

- **Gramática.** "Densidade dupla **da da** Rússia", "o regímen é de todo diferente **do do** Purus", "arrendou-a a uns" na grafia antiga ("arrendou **a a** huns").
- **Letra citada como letra.** "As vogais tónicas **e e** o", "ensinando-lhe que **o o** no fim vale u".
- **Sobrenome que começa por "de".** "Lei **de de** Havilland", "a obra **de de** Momper", "o espaço **de de** Sitter".
- **Verso, refrão e jogo de palavras.** "Com bronzes **bronzes**, e com ferros **ferros**", "em tão estreito **estreito**".

## Um erro meu de leitura

No desenvolvimento, registrei que cerca de 12 das 898 correções mantidas (1,3%) estragavam texto certo. Estava errado. Reli as 137 do Wikisource depois da conferência, e cerca de 40 delas estragam: "com a cabeça próxima **da da** moça", "um escrito com **e e** outro escrito com i". Eu tinha lido com cuidado as correções que a regra retirava e por alto as que ela mantinha, sobretudo as de palavra gramatical, que tomei por deslize.

A conferência existe para isso. Na próxima rodada, as correções mantidas do desenvolvimento também são lidas uma a uma e registradas antes de fixar a regra.

## O que fica

- Um instrumento que acha palavra repetida em página publicada, e a leitura de 1.184 casos com a resposta certa. As duas metades passam a ser desenvolvimento.
- A medida do dano na versão publicada, que nenhum erro injetado mostrava.

## O que esta rodada não prova

Nenhuma metade é o holdout independente. Quem leu e rotulou foi o agente que escreveu o código. Não houve revisão humana, e a 1.0 continua dependendo de H1 e H2.

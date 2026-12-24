# Auditoria da v0.25

O mantenedor abriu a rodada em 24/12/2026 ("pode abrir a v0.25 começando pela citação em francês"). O plano ([PLAN.md](PLAN.md)) foi fixado antes de qualquer correção. A evidência bruta fica fora do repositório, em `../v012-integral-evidence/v025-*`, com selo de hashes.

## Resumo

| Medida, em texto nunca lido (314 textos) | Antes | Depois |
|---|---|---|
| citações alteradas pelo PROOFREAD, com um erro posto nelas | 25 de 124 | 0 de 124 |
| correções devidas fora da citação que são entregues, quando a citação também tem um erro | 15 de 106 | 106 de 106 |
| trechos em francês ou inglês alterados, com um erro posto neles | 42 de 56 | **40 de 56** |
| sinais em texto publicado | 10 | os mesmos 10 |
| R9 | 1.411 de 1.411 | 1.411 de 1.411 |

A regra de citação está confirmada. A de idioma ganhou pouco: ver abaixo.

## O defeito

O caso de partida era "J'ai tendance à regarder", numa citação, de que a correção automática tirava o acento. Ao reproduzi-lo, apareceram dois defeitos maiores:

1. **Citação.** A [SKILL](../../../SKILL.md) promete que citações não mudam, e o `compare` acusa quando mudam. O `diagnose` não sabia o que é citação e a corrigia, em qualquer idioma. Com palavra repetida, a trava recusava o resultado, e todas as outras correções do texto se perdiam.
2. **Idioma.** O idioma era decidido para o texto inteiro. Um trecho estrangeiro recebia a gramática do português, sem aviso.

## A correção (`2b221e4`, `aadc38f`)

- **Citação:** o erro formal dentro de aspas ou de bloco `>` vira sugestão, com a forma indicada, e deixa de ser erro confirmado. Um texto inteiro entre aspas é o texto a revisar, não uma citação.
- **Idioma:** uma frase ou citação cujas palavras gramaticais são do francês ou do inglês não passa pela gramática do português nem pela busca de palavra repetida.
- **"do" não é inglês:** a palavra estava na lista de palavras só inglesas, contra o comentário do próprio código. Um texto curto em português com muitos "do" era tomado por inglês e pulava a gramática. Tirá-la não muda o idioma de nenhum dos 3.741 textos já lidos.

Foram duas tentativas, o máximo do plano. A primeira usava a definição de citação do `compare`, que para em 300 caracteres, e deixou passar três falas longas. A segunda vai até a marca que fecha a citação, dentro do parágrafo. É mais larga que o `compare`, ao contrário do que o plano dizia.

**Perda aceita:** um deslize real numa citação em português não é mais corrigido sozinho. Nos 3.741 textos já lidos isso aconteceu uma vez ("à qualquer cidadão comum"); com o registro declarado formal, seriam duas ("Fazem 12 anos").

## Medidas

**Desenvolvimento, 34 conjuntos já lidos.** Nenhum tipo de erro injetado cai em percepção. Um sinal publicado some, e é o francês do caso de partida. Li os 43 trechos que a regra chama de estrangeiros em textos em português: todos são. A primeira versão do limiar tomava 17 frases em português por inglês, por causa de "do".

**Instrumento.** Dois erros dele foram corrigidos antes de qualquer texto novo: a palavra repetida caía no mês de uma data, que a trava não deixa mexer por outro motivo; e a mesma palavra repetida fora da citação contava como citação alterada.

**Conferência, uma vez, `90778cf` contra `aadc38f`:**

| Conjunto novo | Textos | Citações alteradas | Correções devidas entregues | R9 |
|---|---|---|---|---|
| `news-thirteenth` | 120 | 21 → 0 de 74 | 12 → 61 de 61 | 561 de 561 |
| `science-2025c` | 120 | 1 → 0 de 27 | 2 → 26 de 26 | 627 de 627 |
| `foreign-wiki` | 74 | 3 → 0 de 23 | 1 → 19 de 19 | 223 de 223 |

| Critério | Resultado |
|---|---|
| 1. erros injetados | nenhum tipo caiu |
| 2. sinais em texto publicado | idênticos |
| 3. citação intacta | cumprido |
| 4. trecho estrangeiro | cumprido **pela letra**: 42 → 40; nenhuma frase em português tomada por estrangeira |
| 5. gênero, planner e R9 | sem mudança; nenhuma linha perdida |

## O critério 4, sem enfeite

O plano pedia "menos trechos alterados que o congelado", e dois a menos cumprem isso. É um ganho mínimo. A regra decide por frase ou por citação, e a maioria dos trechos do `foreign-wiki` está **no meio de uma frase em português, sem aspas**: títulos, nomes de órgãos, expressões entre parênteses. Aí as palavras em português dominam a frase, e a regra não age.

- Nos textos publicados não houve dano: a única correção automática num trecho marcado foi um deslize de verdade ("à la la Faculté").
- Uma frase estrangeira inteira e sem aspas quase não apareceu nesse conjunto. Essa parte só está confirmada nos textos já lidos.
- O conjunto tem 60 parágrafos com francês e 14 com inglês, dos 60 previstos: a coleta parou no limite de 3.000 páginas.

## Registrado, sem correção

| Padrão | Casos |
|---|---|
| trecho estrangeiro no meio de uma frase em português, sem aspas: um erro posto nele ainda é corrigido | 40 de 56 no conjunto dirigido; nenhum dano em texto publicado |
| o `compare` não reconhece citação com mais de 300 caracteres: mudar uma palavra nela não gera o alerta de citação | não medido; muda alertas graves e pede plano próprio |
| uma correção que a trava recusa derruba todas as outras do mesmo texto (fora de citação: "2 de junho junho de 2005") | visto só com erro injetado em data |
| plural falso em "cidadãos seus serem"; só sugestão | 1, em `news-thirteenth` |

## O que esta rodada não prova

Nenhum conjunto daqui é o holdout independente: o projeto escreveu as regras de todos. Não houve revisão humana. A 1.0 continua dependendo de H1 e H2, com o [pacote da v0.24](../v0.24/HUMAN_REVIEW.md) pronto para envio.

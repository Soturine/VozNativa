# Plano congelado da v0.25 (T2)

Fixado antes de qualquer correção e antes de qualquer leitura do décimo segundo conjunto. O commit deste plano é o **código congelado**.

## O que foi visto

Nos 3.741 textos já lidos, a correção automática age 17 vezes, 3 delas entre aspas: uma citação em francês, que ela estraga, e dois deslizes reais em falas citadas em português. Pela linha de comando (`rewrite --mode PROOFREAD`), com frases inventadas:

| Caso | O que acontece |
|---|---|
| francês entre aspas, "J'ai tendance à regarder" | tira o acento; o `compare` acusa `quote_form_changed`, grave |
| português entre aspas, "voltaram à estudar" | igual |
| francês sem aspas | tira o acento, e **nada avisa** |
| "nous nous aimons" entre aspas | corta uma palavra; a trava recusa o resultado, e **todas as outras correções do texto se perdem** |

Em três conjuntos já lidos (`news-eleventh`, `news-twelfth`, `science-2025`), pus uma palavra repetida na citação e outra fora dela. A correção de fora é entregue em 137 de 138 casos quando a citação está limpa, e em 5 de 138 quando a citação também tem o deslize. Com "à" antes de infinitivo, 17 de 17 citações saem alteradas.

## Causas

1. **Citação.** A [SKILL](../../../SKILL.md) promete que citações não mudam, e o `compare` cobra isso. O `diagnose` não sabe o que é citação.
2. **Idioma.** O idioma é decidido para o texto inteiro. Um trecho em francês ou inglês dentro de um texto em português recebe a gramática do português.

## Mudança (T3)

**R1. Citação.** Dentro de aspas, pela mesma definição que o `compare` usa, e em bloco de citação (`>`), um erro formal vira **sugestão** e deixa de ser erro confirmado. Ele continua apontado, com a forma sugerida. Exceção: o texto inteiro entre aspas é o texto a revisar, não uma citação.

**R2. Trecho estrangeiro.** Uma frase, ou um trecho entre aspas, cujas palavras gramaticais são do francês ou do inglês não passa pela gramática do português nem pela busca de palavra repetida. Só esses dois idiomas: são os que têm formas que as regras confundem ("à" antes de infinitivo, "nous nous", "as" antes de adjetivo). O limiar é ajustado nos textos já lidos, onde leio **todos** os trechos que a regra chama de estrangeiros.

Perda aceita: um deslize real dentro de uma citação em português deixa de ser corrigido sozinho.

Teste vermelho antes da correção, no máximo duas tentativas.

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento (já lidos) | os 34 até a v0.24 |
| Conferência (nunca lidos) | `news-thirteenth` e `science-2025c`, 120 textos cada |
| Conferência dirigida (nunca lida) | `foreign-wiki`: parágrafos da Wikipédia em português com um trecho de cinco palavras ou mais marcado como francês ou inglês (`{{lang|fr|…}}`), até 60 de cada |

A etiqueta de idioma do `foreign-wiki` é de quem editou a página, e não da regra. A regra dos conjuntos está em `scripts/v025_build_conference_corpora.py`, no mesmo commit deste plano. O conjunto dirigido diz se a regra funciona, e não com que frequência o caso ocorre. Nada disso é o holdout independente da 1.0.

## Critérios

No desenvolvimento e depois na conferência, uma vez, código congelado contra o novo:

1. **Erros injetados** (semente 18): nenhum tipo cai em percepção. Dentro de aspas, a resposta passa de correção automática para sugestão; fora delas, não muda.
2. **Sinais em texto publicado:** nenhum deslize real deixa de ser apontado, e os alarmes falsos não aumentam.
3. **Citação intacta:** com um erro injetado em cada citação, o PROOFREAD do código novo não altera nenhuma, e uma correção devida fora da citação continua sendo feita.
4. **Trecho estrangeiro** (`foreign-wiki`): com uma palavra repetida injetada no trecho marcado, o código novo altera menos trechos que o congelado. Nenhuma frase em português é tomada por estrangeira: leio todas as que a regra pegar fora dos trechos marcados.
5. **Gênero, planner e R9:** nenhuma linha de R9 perdida; o planner só muda onde o erro está em citação ou em trecho estrangeiro.

**Se algum critério falhar, a correção não entra na candidata.** Nenhum ajuste depois da conferência.

## Parada

Depois da conferência, a rodada fecha. A tag e a pre-release dependem da confirmação do mantenedor, e a v0.26 não abre sozinha.

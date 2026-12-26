# Plano congelado da v0.39, frente C3: troca de um valor por outro da mesma classe

Fixado em 25/12/2026, antes de escrever a regra e antes de sortear os textos da conferência.

## O problema, medido

`scripts/experiments/v039_invariants.py` pôs 1.121 mudanças em textos já lidos, no começo, no meio e no fim. Quase todas foram apontadas em qualquer posição: número, porcentagem, moeda, dia da semana, negação, nome, sigla e frase apagada. Passaram em silêncio três famílias, e uma sonda com frases inventadas mostrou que o buraco é maior:

| Troca | Hoje |
|---|---|
| "R$ 30 por mês" por "por ano"; "5% ao ano" por "ao mês" | silêncio |
| "80 km/h" por "80 m/s"; "5 mg/kg" por "5 mg/dia"; "50 m²" por "50 km²" | silêncio |
| "em agosto" por "em maio"; "no inverno" por "no verão"; "de manhã" por "à noite" | silêncio |
| "o primeiro lote" por "o segundo lote"; "norte" por "sul"; "direita" por "esquerda" | silêncio |
| "pode-se inferir" por "deve-se inferir" | silêncio |
| "80 km/h" por "80 quilômetros por hora"; "50 m²" por "50 metros quadrados" | **reprova**, e o valor é o mesmo |

## A hipótese

Não são regras por palavra. São **classes fechadas**: conjuntos pequenos em que os membros se excluem (os meses, as estações, os pontos cardeais, os ordinais, as unidades). Numa frase alinhada, um membro que some e outro da mesma classe que aparece é troca de valor. Sumir sozinho, ou aparecer sozinho, não é.

- As classes entram em `voznativa/data/semantic_classes.json`, ao lado dos qualificadores que já funcionam assim, e geram pergunta `major` (`closed_value_changed`), nunca reprovação.
- A taxa por tempo ("por mês", "ao mês", "/mês", "a cada mês") passa a ser a mesma classe de "mensal", que já existe.
- As unidades com nome e símbolo (m², hectare, tonelada, volt, milha…) entram na tabela de unidades, onde a troca já reprova e a grafia equivalente já passa.

## Conjuntos

- **Desenvolvimento:** `news-seventeenth`, `science-2025d`, `speech-2024`, `source-random`, e as frases inventadas dos testes.
- **Conferência:** parágrafos de 25 a 160 palavras do Wikivoyage e de uma parte da Wikipédia em português que nenhuma rodada usou (`pages-articles5`, segunda parte), nos dumps de 01/12/2026 já baixados. `scripts/experiments/v039_values.py build`, semente 39, um parágrafo por página. O texto fica fora do repositório.
- **Reescritas de verdade:** 120 desses parágrafos, 90 deles com alguma das formas, reescritos por um modelo pequeno (`claude -p`, Haiku, sem ferramentas) com o pedido "reescreva mantendo todo o conteúdo". Os textos são públicos (CC BY-SA). O modelo não sabe o que se mede.

## Critérios

Uma vez, o código de `518d486` contra o novo.

1. **Troca:** em cada classe com 20 casos ou mais, 95% das trocas geram pergunta ou reprovação. Classe com menos é publicada sem decidir.
2. **Mesma coisa com outra grafia** ("/mês" e "por mês", "km/h" e "quilômetros por hora", "m²" e "metros quadrados", "hectares" e "ha"): 95% ou mais sem nenhum alerta `major` ou `critical` novo, e nunca mais reprovações do que hoje.
3. **Reescrita de verdade:** leio cada alerta que só o código novo dá. Os que não apontam mudança de sentido ficam em até 3% das reescritas.
4. **Nada se perde:** todo alerta que o código congelado dá nas trocas e nas reescritas continua, salvo a reprovação por grafia equivalente, lida uma a uma.
5. **R9:** nenhuma linha perdida em dez conjuntos já lidos e nos novos.

**Falhou um, a parte que falhou sai** (uma classe pelo critério 1; o conjunto todo pelos outros). No máximo duas tentativas, a segunda com textos novos.

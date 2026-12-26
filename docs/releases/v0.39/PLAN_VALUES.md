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

---

# Primeira tentativa: reprovada em 11 classes de 20

Em 25/12/2026, 1.321 trocas em textos novos (`98fde6d` contra `518d486`). A regra passou a apontar quase tudo que antes era silêncio, mas o critério era 95% por classe, e só metade chegou lá:

| Classe | casos | antes | depois |
|---|---|---|---|
| mês | 76 | 12 | 71 (93%) |
| estação | 80 | 7 | 74 (93%) |
| ordinal, masculino e feminino | 157 | 29 | 139 (89%) |
| ponto cardeal | 80 | 33 | 72 (90%) |
| lado | 59 | 13 | 48 (81%) |
| máxima e mínima | 45 | 3 | 39 (87%) |
| superior e inferior | 48 | 6 | 43 (90%) |
| dentro e fora | 80 | 6 | 75 (94%) |
| parentesco | 42 | 2 | 36 (86%) |
| taxa por tempo | 62 | 4 | 55 (89%) |
| taxa com barra | 40 | 0 | 32 (80%) |

Passaram: parte do dia, maior e menor, melhor e pior, acima e abaixo, "pode-se" e "deve-se", unidades. **Grafia equivalente: das 380, 246 eram reprovadas e agora 1.** Nas 120 reescritas, 9 alertas novos, 2 deles sem motivo.

# Segunda tentativa, a última

Fixada antes de sortear os textos dela.

**O que muda.** A regra olhava se o membro sumiu da vizinhança. Quando o texto já cita os dois ("a Primeira… e a Segunda Guerra"), nada some. Agora ela **conta**: na frase alinhada um membro aparece menos vezes no texto todo, e outro da mesma classe aparece mais. As taxas por tempo e por medida ("por dia", "/kg") passam a ser uma classe só. "A segundo plano" e "cada dia mais" deixam de contar como taxa.

**Conjuntos.** Os da primeira tentativa viram desenvolvimento. Conferência: outra parte da Wikipédia (`pages-articles6`, primeira parte) e as páginas do Wikivoyage que o primeiro sorteio não usou, com 120 reescritas novas. `v039_values.py build --draw 2`.

**Critérios:** os mesmos cinco, sem mudança. Falhou uma classe, ela sai; falhou outro critério, sai a regra das classes. As unidades são conferidas pelos mesmos critérios.

## Resultado da segunda tentativa: passou

Código novo `537fa8d`, congelado `518d486`, textos nunca vistos.

| Critério | Resultado |
|---|---|
| 1. cada classe com 20 casos ou mais aponta 95% das trocas | todas entre **96,7% e 100%** |
| 2. grafia equivalente quase nunca alerta (até 5%) | 1 alerta novo em 341 (0,3%); as reprovações que havia ali acabaram |
| 3. nas 120 reescritas, os alertas novos têm motivo | nenhum alerta novo, nenhum perdido |
| 4. nada que já era visto se perde | só saíram os alertas das grafias equivalentes |
| 5. R9 e suítes | 4.691 linhas em dez conjuntos já lidos, nenhuma perdida |

| Classe | antes | depois |
|---|---|---|
| mês | 9 de 60 | 58 de 60 |
| estação | 9 de 58 | 58 de 58 |
| ordinal | 32 de 128 | 128 de 128 |
| ponto cardeal | 39 de 80 | 80 de 80 |
| lado | 4 de 42 | 42 de 42 |
| dentro e fora | 7 de 80 | 80 de 80 |
| "pode-se" e "deve-se" | 0 de 53 | 53 de 53 |
| taxa por tempo | 3 de 56 | 56 de 56 |
| taxa com barra | 1 de 41 | 41 de 41 |
| unidades | 164 de 183 | 182 de 183 |

**O R9 achou uma quebra**, e não uma linha errada: num texto literário, uma data cortada pela linha ("dezembro de / 1860") derrubava o `compare`. Foi corrigida em `060569e`, com teste, e o R9 acima já é o do código corrigido. A correção não muda nenhum resultado das tabelas: antes dela o programa parava.

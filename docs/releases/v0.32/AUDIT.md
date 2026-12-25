# Auditoria da v0.32

O alvo era o PROOFREAD deixar de passar ao singular um plural certo de "fazer" ou "haver". **As duas tentativas foram reprovadas e nada entrou.** O código é o mesmo da `0.29.0rc1`, por isso não há tag nem pre-release desta rodada.

Os planos foram escritos antes de cada medida: [PLAN.md](PLAN.md) e [PLAN_2.md](PLAN_2.md). As correções do código congelado foram lidas e registradas antes de rodar o código novo ([primeira](../../../evals/v032/LABELS.json), [segunda](../../../evals/v032/LABELS_2.json)). A evidência bruta fica em `../v012-integral-evidence/v032-*`, com selo de hashes.

## O que a varredura achou

Em 3,58 milhões de palavras publicadas, sem registro declarado, as correções automáticas além da palavra repetida foram 31, todas de crase e todas certas. Com o registro formal declarado aparece o defeito desta rodada: "os deputados **fizeram** um minuto de silêncio" vira "fez um minuto".

Nas três leituras da rodada, o código publicado faz 624 correções nessas duas regras, com registro formal:

| Regra | Correções | Estragam plural certo |
|---|---|---|
| "fazer" com tempo | 74 | 47 (64%) |
| "haver" | 550 | 94 (17%) |

O defeito só altera o texto quando a pessoa declara um registro formal (acadêmico, técnico, jornalístico ou profissional). Sem isso, a pessoa vê uma sugestão, que pode estar errada do mesmo modo.

## Conferência

Código congelado (`f899541`) contra o novo, uma vez por tentativa:

| Critério | 1ª (`3b15fad`) | 2ª (`4cb9a9b`) |
|---|---|---|
| 1. "fazer", plurais certos poupados (mínimo 85%) | 13 de 13 | 14 de 14 |
| 2. "haver", poupados (mínimo 35%; na 2ª, 60%) | 6 de 29 (20,7%), **reprovado** | 30 de 52 (57,7%), **reprovado** |
| 3. deslizes mantidos (mínimo 95%; "haver" 98%) | 153 de 154; "haver" 151 de 151 | 156 de 166 (94,0%); "haver" 150 de 156 (96,2%), **reprovado** |
| 4. correções que ainda estragam (máximo 8%) | 23 de 176 (13,1%), **reprovado** | 22 de 178 (12,4%), **reprovado** |
| 5. nada novo | 0 | 0 |
| 6. conjuntos já lidos | NOT_RUN | NOT_RUN: a decisão já estava tomada |

Critério que falha retira a mudança. A regra saiu em `1b00796`, sem ajuste.

## Onde falha

A segunda conferência separa bem os dois tipos de texto:

| Fonte | Poupados | Deslizes mantidos | Ainda estragam |
|---|---|---|---|
| Wikipédia, duas partes | 15 de 15 | 123 de 125 | 0 de 123 |
| Páginas digitalizadas do Wikisource | 29 de 51 | 33 de 41 | 22 de 55 (40%) |

Em texto atual, a regra fez o que se esperava. Em texto dos séculos XVI a XVIII, "haver" quer dizer obter ou considerar com frequência ("**houveram** que era hum braço do rio Nilo", "de que **houveram** filhos"), muitas vezes diante de um plural, e com letras trocadas pela digitalização. A forma da frase não basta ali.

O critério somava as fontes. Separar as fontes depois de ver o resultado seria escolher a conta que passa, e por isso a mudança sai inteira.

## O que fica

- Uma ideia que resistiu a duas conferências em "fazer": 27 de 27 plurais certos poupados, em fontes diferentes, e nenhuma correção errada restante.
- 624 correções lidas, com a resposta conhecida.
- Para uma próxima rodada: em texto de grafia antiga, "haver" não deveria ser corrigido sozinho, seja qual for a forma da frase. É uma pergunta diferente da desta rodada, e precisa de plano e fontes novos.

## O que esta rodada não prova

As páginas são de texto publicado, com poucos casos de "fazer" (74). Quem leu e rotulou foi o agente que escreveu o código. Nenhuma fonte é o holdout independente, e a 1.0 continua dependendo de H1 e H2.

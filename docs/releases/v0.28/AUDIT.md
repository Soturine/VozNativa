# Auditoria da v0.28

A rodada tinha um alvo: proteger a citação que abre num parágrafo e fecha em outro. **As duas tentativas foram reprovadas e nada entrou.** O código é o mesmo da `0.27.0rc1`, por isso não há tag nem pre-release desta rodada.

O [plano](PLAN.md) e os adendos ([PLAN_2](PLAN_2.md), [PLAN_3](PLAN_3.md)) foram escritos antes da medida que cada um governa. As passagens de cada conjunto foram lidas e registradas antes de medir qualquer versão ([LABELS.json](../../../evals/v028/LABELS.json)). A evidência bruta fica em `../v012-integral-evidence/v028-*`, com selo de hashes.

## Primeira tentativa (`c7824ea`)

Medida em `cross-news`: 66 notícias, 84 passagens lidas. Protegeu 46 de 51 citações, mas juntou 4 de 19 aspas esquecidas à fala seguinte. O limite era uma em dez.

As quatro têm a mesma forma: dois parágrafos, e os dois abrem aspas (`“Fala um. ¶ “Fala dois”, disse Fulano.`). Pode ser uma fala de dois parágrafos ou duas falas em que a primeira ficou sem fechar. O texto não diz qual das duas é.

## Segunda tentativa (`734c95e`)

A forma duvidosa deixou de ser protegida; nela, o PROOFREAD só sugere. As formas claras continuaram protegidas.

| Critério | `cross-voices` | `cross-source` |
|---|---|---|
| Textos e passagens lidas | 100 e 118 | 100 e 101 |
| 1. palavra apagada apontada (mínimo 80%) | 78 de 82 (95%) | **63 de 79 (79,7%)** |
| 1. palavra trocada | 78 de 82 | **63 de 79 (79,7%)** |
| 1. número trocado | 27 de 28 | **19 de 24 (79,2%)** |
| 1. acento tirado | 59 de 62 | 61 de 76 (80,3%) |
| 1. vírgula tirada | 72 de 76 | 58 de 72 (80,6%) |
| 1. aspas tiradas | 83 de 86 | 73 de 79 |
| 1. forma duvidosa: sai igual do PROOFREAD (mínimo 80%) | 2 de 2 | **6 de 8 (75%)** |
| 2. passagens que não são citação, juntadas (máximo 10%) | 2 de 27 | 1 de 14 |
| 3. junções certas (mínimo 97%) | 84 de 86 (97,7%) | 68 de 69 (98,6%) |
| 4. unir os parágrafos: alertas nas citações protegidas | 0 de 81 | 0 de 63 |
| 5. citações comuns e misturadas | nenhuma perdeu alerta | nenhuma perdeu alerta |
| 6. R9 | nenhuma linha perdida (454) | nenhuma linha perdida (432) |
| 7. citações protegidas que o PROOFREAD altera | 0 | 0 |

`news-seventeenth` (120 notícias sorteadas) não tem citação entre parágrafos, e nada muda nela. `source-random` não foi medido, porque a decisão já estava tomada; continua sem leitura.

**A diferença foi de uma citação:** com 64 de 79 o critério estaria cumprido. Somando os dois conjuntos, a taxa seria de 88%, mas o critério vale por conjunto e foi assim que reprovou a primeira tentativa. Trocar a conta depois do resultado seria baixar o critério. O plano não previa terceira tentativa, e a regra saiu em `1cb0731`.

## O que a leitura ensinou

- **Livro antigo não segue um hábito.** Das 16 citações de forma clara perdidas no Wikisource, em 8 só alguns parágrafos reabrem as aspas. A regra exige todos ou nenhum.
- **Notícia raramente tem o problema.** Nenhum caso em 120 notícias sorteadas. Os conjuntos dirigidos medem se a regra funciona, não a frequência.
- **Outros sinais fazem papel de aspa.** Na Global Voices, dois tracinhos (`″`) fecham várias citações, e aspas de abrir aparecem no fim da frase. O código não lê o primeiro.
- **O dano maior está no PROOFREAD.** No código publicado, uma palavra dobrada dentro dessas citações é corrigida em 75 de 79 casos no Wikisource e em 58 de 82 na Global Voices. Nessas citações, a segunda tentativa baixou isso para 15 e 2.

## Uma ressalva sobre a contagem

Entre as 27 passagens de `cross-voices` que não são citação, 9 começam num sinal que fecha a frase anterior, desenhado como abertura. Não são aspas esquecidas no sentido estrito. Sem elas, a conta do critério 2 seria 2 em 18 (11%), acima do limite. A lista foi registrada antes da medida e por isso vale como está, mas o critério passou com menos folga do que parece.

## O que fica

- Três conjuntos dirigidos e um sorteado, com manifestos e leitura: 308 passagens. Todos passam a ser desenvolvimento.
- O instrumento conta a forma duvidosa à parte.
- Uma fonte nova com licença aberta: Global Voices em Português (CC BY 3.0).

## O que esta rodada não prova

Nenhum conjunto daqui é o holdout independente. Quem leu e rotulou as passagens foi o agente que escreveu o código. As mudanças foram postas por um script. Não houve revisão humana, e a 1.0 continua dependendo de H1 e H2.

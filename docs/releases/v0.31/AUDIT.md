# Auditoria da v0.31

O alvo era o da v0.30: o PROOFREAD deixar de apagar a palavra repetida que é do texto. **As duas tentativas foram reprovadas e nada entrou.** O código é o mesmo da `0.29.0rc1`, por isso não há tag nem pre-release desta rodada.

Os planos foram escritos antes de cada medida: [PLAN.md](PLAN.md) e [PLAN_2.md](PLAN_2.md). As correções que o código congelado faz em cada metade foram lidas e registradas antes de rodar o código novo ([primeira](../../../evals/v031/LABELS.json), [segunda](../../../evals/v031/LABELS_2.json)). A evidência bruta fica em `../v012-integral-evidence/v031-*`, com selo de hashes.

## Conferência

Código congelado (`a5ce439`) contra o novo, uma vez por metade, em páginas que o projeto nunca tinha lido da Wikipédia (parte 2), do Wikilivros e do Wikiquote:

| Critério, na soma dos sites | 1ª tentativa (`1d8f2e8`) | 2ª tentativa (`c324d11`) | Resultado |
|---|---|---|---|
| 1. repetições do texto poupadas (mínimo 90%) | 442 de 499 (88,6%) | 406 de 456 (89,0%) | **reprovado** |
| 2. deslizes que continuam corrigidos (mínimo 97%) | 974 de 1.006 (96,8%) | 922 de 955 (96,5%) | **reprovado** |
| 3. correções feitas que estragam texto certo (máximo 2%) | 57 de 1.031 (5,5%) | 50 de 972 (5,1%) | **reprovado** |
| 4. correções que não existiam antes (nenhuma) | 0 | 0 | cumprido |
| 5. conjuntos já lidos | cumprido | NOT_RUN: interrompido, a decisão já estava tomada | — |

Por site, na segunda tentativa:

| Site | Critério 1 | Critério 2 | Critério 3 |
|---|---|---|---|
| Wikipédia, parte 2 | 308 de 344 (89,5%) | 778 de 804 (96,8%) | 36 de 814 (4,4%) |
| Wikilivros | 83 de 91 (91,2%) | 126 de 132 (95,5%) | 8 de 134 (6,0%) |
| Wikiquote | 15 de 21 (71,4%) | 18 de 19 (94,7%) | 6 de 24 (25,0%) |

Critério que falha retira a mudança. A regra saiu em `7e811a8`, sem ajuste.

## O que o código publicado faz

Nas duas metades, 2.916 correções automáticas de palavra repetida; 955 estragam texto certo (32,8%). É a mesma proporção da v0.30 (33,2%), em fontes diferentes. São páginas publicadas e revistas, onde o deslize é raro. Num rascunho a proporção de deslizes é maior, e estes números não valem como taxa de erro em uso comum.

As duas tentativas reduziam o dano a cerca de um sexto. Ainda assim, uma em cada vinte correções estragaria texto certo, e parte dos deslizes deixaria de ser corrigida.

## Por que falhou

**Um artigo pesa muito.** Das 50 correções que ainda estragam, 25 são da biografia de Lee de Forest ("a sogra **de de** Forest"). A regra só reconhece o sobrenome quando ele está na lista ou quando o texto o mostra depois de um nome, e ali não o reconheceu. Isso não salva a tentativa. Sem o artigo inteiro, o critério 1 passaria (403 de 428, 94,2%), mas o 3 ficaria em 2,6% e o 2 não mudaria.

**As outras 25 dependem de entender a frase.** Alguns exemplos:

- verbo e preposição: "o grupo **para para** comer";
- sujeito subentendido: "um sexto **da da** Terra", "neto **do do** mesmo nome";
- citação literária: "do **mundo mundo** vasto mundo";
- palavra citada: "um **miríade miríade**, ou 100 milhões".

**Os deslizes perdidos são o preço dos sinais.** "Trata-se de um **dos dos** cinco gêneros" foi poupado porque "um" também aparece em comparações. Cada sinal novo que poupa texto certo custa alguns deslizes. Os dois critérios puxam em sentidos opostos, e a margem entre eles foi menor que a variação de uma fonte para outra.

**A estimativa era incerta, e o plano dizia isso.** Nas três amostras medidas antes do ajuste, a regra poupou 91,4%, 89,9% e 94,2%. Só a última cumpria os três critérios.

## O que fica

- 7.325 correções em texto publicado lidas com a resposta conhecida: 2.916 nas conferências desta rodada e 4.409 em quatro fontes extras, além das 2.414 da v0.30.
- Uma conclusão: reconhecer exceções por sinais de superfície não chega aos 90/97/2. O alvo não volta por esse caminho.

## Decisão que cabe ao mantenedor

Há uma saída que não depende de reconhecer exceção nenhuma: a palavra repetida deixar de ser corrigida sozinha e virar sempre sugestão, como as citações desde a v0.25. Isso zera o dano e também zera a correção automática do deslize mais comum. É uma troca de produto, não uma melhora de regra, e por isso não foi feita aqui.

## O que esta rodada não prova

Nenhuma metade é o holdout independente. Quem leu e rotulou foi o agente que escreveu o código. Não houve revisão humana, e a 1.0 continua dependendo de H1 e H2.

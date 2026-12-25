# Plano congelado da v0.32 (T2)

Fixado em 25/12/2026, antes de qualquer correção no repositório e antes de abrir a metade de conferência. O commit deste plano é o **código congelado**; em `voznativa/` ele é o da `0.29.0rc1`.

## Como o alvo foi escolhido

As rodadas v0.30 e v0.31 mostraram que uma correção automática pode estragar texto publicado sem que os erros injetados mostrem. Medi as outras correções automáticas do PROOFREAD em páginas publicadas, com e sem registro formal declarado:

| Registro | Palavras | Correções, fora a palavra repetida | O que apareceu |
|---|---|---|---|
| não declarado | 3,58 milhões | 31, todas de crase | as 31 estão certas |
| formal, declarado | 4,18 milhões | 64 | as 25 de crase estão certas; "fazer" e "haver" erram |

## O problema

Com o registro formal declarado, o PROOFREAD troca sozinho o plural de "fazer" e "haver" pelo singular. Isso está certo em "fazem dois anos que saiu" e "houveram atrasos". Está errado quando alguém faz a ação ou quando "haver" é auxiliar:

- "os deputados **fizeram** um minuto de silêncio" → "fez um minuto";
- "quando as mulheres **fazem** 30 anos" → "faz 30 anos";
- "candidatos que **hajam** concluído a série" → "haja concluído".

Na metade de desenvolvimento, lida inteira:

| Regra | Correções automáticas | Estragam plural certo |
|---|---|---|
| "fazer" com tempo | 34 | 20 (59%) |
| "haver" | 162 | 13 (8%) |

## Mudança (T3)

1. **"Fazer".** Corrige sozinho só com sinal de tempo decorrido: "que" ou "desde" depois do tempo, ou a frase inteira ("Fazem seis meses."). Não aponta nada quando há sinal de que alguém fez: quantidade no singular ("um minuto"), "antes", "depois" ou "de…" depois do tempo, ou uma palavra em -s, "que" ou "quando" logo antes do verbo. No resto, sugere e explica a diferença.
2. **"Haver".** Não é "existir" em "bem hajam" e "mal hajam", nem como auxiliar: particípio em -ído ("concluído"), advérbio ou sujeito entre os dois ("hajam legitimamente recusado", "hajam os alunos terminado"), pronome e infinitivo ("haverão te ouvir").

Fica de fora "haver" com o sentido antigo de obter ("houveram vista da ilha"): 7 das 13 no desenvolvimento, todas em texto antigo. Também fica de fora a forma sem quantidade ("faziam mais de dois anos").

Nenhum verbo que hoje não é apontado passa a ser. Teste vermelho antes; no máximo duas tentativas.

Estimativa no desenvolvimento, com um protótipo ajustado nele: 26 dos 33 plurais certos poupados (20 de 20 em "fazer", 6 de 13 em "haver"); 161 dos 163 deslizes ainda corrigidos (12 de 14 e 149 de 149).

## Conferência

A outra metade das páginas dos mesmos dez dumps, separada pelo hash do número da página em `scripts/experiments/v032_impersonal.py`, no mesmo commit. O projeto já leu palavras repetidas em parte dessas páginas, mas nunca estes verbos. As 29 páginas cujos casos apareceram na varredura acima estão listadas no script e ficam fora.

**Leitura antes da medida:** leio toda correção automática que o código congelado faz na metade de conferência, com registro formal, e registro com o hash da lista as que estragam um plural certo. Só depois rodo o código novo. Na dúvida, conta como deslize.

## Critérios

Uma vez, código congelado contra o novo, registro formal declarado, salvo onde diz outra coisa:

1. **"Fazer":** dos plurais certos que o código congelado corrige, 85% ou mais deixam de ser corrigidos sozinhos.
2. **"Haver":** o mesmo em 35% ou mais. A meta é baixa porque o sentido antigo de obter fica de fora.
3. **Deslizes:** 95% ou mais dos deslizes que o congelado corrige continuam corrigidos, somando as duas regras, e 98% ou mais em "haver".
4. **Precisão:** das correções que o código novo ainda faz nas duas regras, no máximo 8% estragam um plural certo.
5. **Nada novo:** nenhum caso passa a ser corrigido, e nenhum caso sem aviso passa a ter aviso, nem com o registro sem declarar.
6. **Conjuntos já lidos:** nenhum tipo de erro injetado cai em percepção; R9 sem linha perdida.

Os números esperados em "fazer" são pequenos, perto de 35 casos. Publico as contagens, não só as taxas. **Se qualquer critério falhar, a mudança sai da versão.** Nenhum ajuste depois da conferência.

## Parada

Se passar: qualificação local com o pacote, CI manual, merge, tag, pre-release e página. Se não passar: a segunda tentativa exige uma conferência nova, em dumps que não estão aqui; sem ela, merge só do registro.

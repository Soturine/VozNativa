# v0.27: terceira tentativa

O mantenedor autorizou em 24/12/2026 ("pode fazer a terceira tentativa"), depois que a [conferência](EXECUTION_STATE.md#conferência) reprovou a T3a. Escrito e commitado **antes** de mudar o código. O [plano](PLAN.md) e o [adendo](PLAN_2.md) continuam valendo no que não muda aqui.

## Causa

Num parágrafo só com aspas retas, a segunda aspa que abre tomava o lugar da primeira. Em `"As crianças sob um "nível crítico", que é o cinco", disse`, só o trecho interno ficava protegido. A regra existia por medo de uma aspa esquecida, mas uma pilha comum já resolve esse caso: a aspa esquecida sobra aberta e não protege nada.

## Mudança

Aspas retas passam a empilhar como as outras. O par de fora vale quando a prosa dentro dele, fora dos pares internos, não atribui a fala ("..., disse o chefe"). No começo de uma linha, a segunda aspa continua tomando o lugar da primeira. Nada mais muda na T3a nem na T3b.

### Acerto feito no desenvolvimento

Escrito em 24/12/2026, antes de listar ou ler qualquer conjunto de conferência desta tentativa. Uma notícia de desenvolvimento (`n12-0106`) traz `"... o bolso. "Vai continuar a financiar?", pergunta. Ao expor ..."`. O "pergunta" vem colado à citação interna e diz quem falou a de dentro, mas a regra o lia como prosa da de fora e derrubava a citação inteira. A atribuição colada ao fim de um par interno deixa de contar. O resto da regra não muda.

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento | os 40 até a v0.26, as 40 notícias `xn-`, e agora `news-fifteenth` e `mixed-quotes` |
| Conferência (nunca lidos) | `news-sixteenth` (120 notícias) e `science-2023b` (120 artigos) |
| Conferência dirigida (nunca lida) | `mixed-quotes-2` (60 notícias) e `nested-quotes` (até 40 notícias) |
| Conferência dirigida (rotulada, nunca medida) | `cross-quotes`: 40 passagens `xs-` e 14 notícias `xo-` |

A regra está em `scripts/v027_build_conference_corpora.py`, no mesmo commit. Os rótulos continuam vindo antes da medida, com o hash da lista.

## Critérios

Os sete do [plano](PLAN.md), com a leitura do critério 5 escrita no [adendo](PLAN_2.md), e mais dois:

8. **Reta dentro de reta** (`nested`): a citação de fora é protegida, e cada tipo de mudança com 20 casos ou mais é apontado em 90% deles ou mais. Se houver menos de 20, publico os números, e vale o critério 5: nenhuma queda em citação legítima.
9. **PROOFREAD dentro das citações quebradas:** com uma palavra dobrada dentro dela, a citação sai igual em todos os casos. É a medida que faltou no desenvolvimento. O instrumento agora a faz em toda citação listada, e o desenvolvimento a roda em **todos** os textos em que a leitura das aspas mudou.

**Se falhar qualquer critério da T3a (1, 4 a 9), a T3a e a T3b saem da candidata. Se falhar só o 2 ou o 3, sai a T3b.** Não há quarta tentativa nesta rodada.

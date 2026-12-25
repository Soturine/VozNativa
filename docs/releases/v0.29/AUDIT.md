# Auditoria da v0.29

A rodada tinha um alvo: que o PROOFREAD não corrija sozinho a fala que abre num parágrafo e fecha em outro. **A mudança cumpriu todos os critérios e entra na versão.**

O [plano](PLAN.md) foi escrito antes da correção, e as passagens dos três conjuntos foram lidas e registradas antes de qualquer medida ([LABELS.json](../../../evals/v029/LABELS.json)). A evidência bruta fica em `../v012-integral-evidence/v029-*`, com selo de hashes.

## O defeito e a correção (`52e7d41`)

Uma citação que atravessa parágrafos não era reconhecida, e o PROOFREAD corrigia dentro dela como se fosse prosa de quem escreve.

Agora, de uma aspa que o parágrafo deixa aberta até o primeiro sinal que fecha sem nada aberto depois dela, a passagem **pode** ser uma citação. Ali um erro formal continua sendo apontado, com a correção sugerida, e a pessoa decide.

A regra não protege essas citações no `compare`. A v0.28 tentou isso duas vezes e foi reprovada, porque uma aspa esquecida tem a mesma forma. Segurar a correção pede menos certeza: se a leitura errar, aparece uma sugestão no lugar de uma correção.

## Conferência

Uma vez, código congelado contra o novo, somando os três conjuntos, como o plano fixou.

| Conjunto novo | Textos | Passagens lidas | Não são citação |
|---|---|---|---|
| `cross-voices-2`, Global Voices (dirigido) | 100 | 109 | 29 |
| `cross-source-2`, Wikisource (dirigido) | 100 | 101 | 5 |
| `source-random`, Wikisource (sorteio) | 120 | 5 | 0 |

| Critério | Limite | Resultado |
|---|---|---|
| 1. citação entre parágrafos sai igual do PROOFREAD | 95% ou mais | **178 de 178** (antes, 40) |
| 2. correções em prosa perdidas | até 2% | **18 de 2.364 (0,76%)** |
| 3. erros publicados que deixam de ser corrigidos fora de citação ou de aspa esquecida | até 1 em 10 | **0 de 2** |
| 4. outras citações que passam a ser alteradas | nenhuma | **0 de 255** |
| 5. `compare` | nenhum resultado muda | cumprido |
| 5. R9 | nenhuma linha perdida | 1.393 linhas, nenhuma perdida |

Por conjunto:

| Conjunto | Citações alteradas, antes | Agora | Correções em prosa perdidas |
|---|---|---|---|
| `cross-voices-2` | 47 de 80 | 0 | 6 de 258 (2,3%) |
| `cross-source-2` | 86 de 93 | 0 | 9 de 300 (3,0%) |
| `source-random` | 5 de 5 | 0 | 3 de 1.806 (0,2%) |

Nos dois conjuntos dirigidos a perda passa de 2%. O critério vale para a soma, o que estava escrito antes da medida; o sorteio pesa mais nela e representa melhor um texto qualquer do que os dirigidos, escolhidos por terem o problema.

### As 18 correções perdidas, lidas uma a uma

- **13 estão dentro de fala citada** que o instrumento contava como prosa, porque ele lista a passagem a partir de outra aspa. Ali, não corrigir sozinho é o certo.
- **5 são narração** (`xh-0069`, `xh-0075`, duas em `sr-0117`, `xv-0085`), todas depois de uma aspa esquecida ou desenhada ao contrário.

### Os dois erros publicados

Os dois eram falsos alarmes que o PROOFREAD aplicaria: "serem os homens **homens**" (`xv-0034`) e "**daqui há** de levar" (`xv-0051`), este dentro de uma carta de 1530. Agora são só sugestões.

## O custo aceito

- **Aspa esquecida:** das 34 passagens que não são citação, 33 podiam ser testadas. O código anterior corrigia em 26 delas, e o novo em nenhuma. O erro continua apontado.
- **Logo depois da aspa:** no teste da v0.25, que põe um erro na prosa vizinha de uma citação, a correção automática caiu de 106 para 98 em 116 casos. O plano não tinha critério para essa medida; ela fica registrada.
- **R9:** um texto (`xv-0051`) deixou de ser editado, pelo falso alarme acima.

## Desenvolvimento

Uma tentativa, das duas permitidas. Nos conjuntos já lidos, as citações alteradas caíram de 276 para 1 em 318, e nenhuma das 3.730 correções dos conjuntos sorteados se perdeu. Teste: `evals/test_v029_maybe_quoted.py`.

## Registrado, sem correção

| Padrão | Nota |
|---|---|
| `compare` não protege a citação entre parágrafos | reprovado duas vezes na v0.28; continua sem promessa |
| "homens homens" e "daqui há de" em prosa | dois falsos alarmes com correção automática, um caso cada |
| dois tracinhos (`″`) no lugar da aspa | herdado da v0.28 |
| trecho estrangeiro no meio de uma frase em português, sem aspas | herdado da v0.25 |

## O que esta rodada não prova

Nenhum conjunto daqui é o holdout independente. Quem leu e rotulou as passagens foi o agente que escreveu o código. Os erros foram postos por um script, sempre uma palavra dobrada. Não houve revisão humana, e a 1.0 continua dependendo de H1 e H2.

# v0.28: segunda e última tentativa

Escrito em 24/12/2026, depois que a conferência de `cross-news` reprovou a primeira tentativa (`c7824ea`) e **antes** de mudar o código. Os outros conjuntos não foram listados, lidos nem medidos. O [plano](PLAN.md) e o [adendo](PLAN_2.md) valem no que não muda aqui.

## O que a conferência mostrou

| Critério, em `cross-news` | Resultado |
|---|---|
| 1. citações legítimas, 80% por tipo | cumprido: 46 de 51 protegidas; palavra apagada, 46 de 51 |
| 2. aspa esquecida, no máximo uma em dez | **não cumprido: 4 de 19 juntadas** |
| 3. precisão, 97% | **não cumprido: 46 de 50** |
| 4 a 7 | cumpridos |

Nas notícias, a aspa esquecida é bem mais comum do que nos textos já lidos: 19 em 70, contra 11 em 111.

| Forma | Junções certas | Junções erradas |
|---|---|---|
| ninguém reabre as aspas | 70 | 0 |
| todos reabrem, três parágrafos ou mais | 4 | 0 |
| **todos reabrem, dois parágrafos** | 62 | **4** |

`“Fala um. ¶ “Fala dois”, disse Fulano.` pode ser uma fala de dois parágrafos ou duas falas em que a primeira ficou sem fechar. O texto não diz qual das duas é.

## Mudança

- **Formas claras** (ninguém reabre, ou três parágrafos ou mais em que todos reabrem): a passagem é uma citação, protegida no `compare` e no PROOFREAD.
- **Forma duvidosa** (dois parágrafos, os dois abrindo): a passagem **não** é valor protegido, como hoje no `compare`. Mas o PROOFREAD deixa de corrigir sozinho dentro dela; o erro vira sugestão. Se for uma fala, ela fica como foi dita. Se for narração, a pessoa ainda vê a sugestão.

As condições da primeira tentativa (verbo de fala, outra citação no meio, dois apóstrofos) continuam nas duas.

**A promessa diminui**, e a documentação vai dizer isso: metade das citações entre parágrafos das notícias está na forma duvidosa.

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento | os 48 até a v0.27 e agora `cross-news` |
| Conferência dirigida (nunca lida) | `cross-source`: 100 passagens do Wikisource; `cross-voices`: até 100 passagens da Global Voices em português (CC BY 3.0) |
| Conferência por sorteio (nunca lida) | `news-seventeenth`: 120 notícias; `source-random`: o começo de 120 obras do Wikisource |

As notícias da Wikinotícias com essa forma acabaram, por isso a fonte nova. Regra em `scripts/v028_build_conference_corpora.py`, no mesmo commit.

## Critérios

Os do plano, com estas leituras:

1. Vale para as formas claras. Na forma duvidosa publico os números, e com uma palavra dobrada dentro dela a citação legítima sai igual do PROOFREAD em 80% dos casos ou mais.
2. e 3. Contam as passagens que o código **protege**. As da forma duvidosa não são protegidas; publico quantas aspas esquecidas há entre elas.
4. a 7. Sem mudança.

**Se qualquer um falhar, a mudança sai e não há terceira tentativa.**

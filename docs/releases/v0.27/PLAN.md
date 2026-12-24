# Plano congelado da v0.27 (T2)

Fixado antes de qualquer correção e antes de qualquer leitura do décimo quarto conjunto. O commit deste plano é o **código congelado**.

## O que foi visto

A rodada começou pelas citações que atravessam parágrafos. Li todas as aspas que não fecham no próprio parágrafo nos 40 conjuntos já lidos (4.353 textos), e o quadro é outro:

| Tipo | Citações | Exemplo |
|---|---|---|
| **aspas misturadas**: abre com um sinal e fecha com outro, no mesmo parágrafo | 113, em cerca de 90 textos | `“A corrupção é uma indústria em crescimento", completou.` |
| **entre parágrafos**: abre num e fecha em outro | 12 | uma nota oficial de dois parágrafos |
| aspa esquecida, que parece citação entre parágrafos | 1 | `“Somos consistentes [...], afirmou Macron em vídeo.` e, no parágrafo seguinte, outra citação |

As misturadas são todas citações de verdade, quase todas falas em notícia. O `compare` não protege nenhuma das 125. Uma mudança por vez:

| Mudança dentro da citação | Misturada: apontada | Entre parágrafos: apontada |
|---|---|---|
| palavra apagada | 18 de 109 | 0 de 12 |
| palavra trocada | 18 de 109 | 0 de 12 |
| acento tirado | 17 de 102 | 0 de 11 |
| vírgula tirada | 14 de 79 | 0 de 11 |
| aspas tiradas | 19 de 113 | 3 de 12 |

Há também alerta falso: tirar uma palavra da prosa logo depois de uma citação misturada é acusado como mudança de citação em 9 de 62 casos, e só unir os parágrafos de uma citação, em 11 de 12.

## Causas

1. A definição de citação (`spans.quotations`) só aceita par do mesmo sinal. Uma aspa sem par no parágrafo não abre nada, e pode deslocar as seguintes, de modo que a prosa entre duas falas é protegida no lugar delas.
2. A linha em branco encerra a citação, por medo de uma aspa esquecida proteger meio texto.

As duas se ligam: sem resolver as misturadas, juntar parágrafos criaria citações falsas (em `n8-0001`, de “publicidade enganosa" até "com clareza”).

## Mudança (T3), em dois commits separados

**T3a, aspas misturadas.** No parágrafo em que os sinais não se casam, cada um é lido pelo papel: o curvo e o angular dizem se abrem ou fecham, o reto é lido pelos vizinhos. O que abre casa com o próximo que fecha, qualquer que seja o desenho. Um par reto aninhado numa citação curva não a encerra. Parágrafo em que os sinais já se casam não muda.

**T3b, entre parágrafos.** Uma aspa que sobra aberta casa com o fechamento num parágrafo seguinte quando:

- o próximo sinal é o fechamento do mesmo tipo; ou
- cada parágrafo seguinte reabre com o mesmo sinal, até o fechamento.

E não casa quando, depois dela e no mesmo parágrafo, a prosa já atribui a fala ("..., afirmou Fulano"): aí falta uma aspa, e não um parágrafo. Unir os parágrafos, com ou sem o sinal que reabre, não muda a citação.

Consequências aceitas: as da v0.26 (números, datas e nomes dentro da citação passam a ser protegidos por ela) e as da v0.25 (um deslize dentro da citação vira sugestão, sem correção automática).

Teste vermelho antes de cada parte; no máximo duas tentativas por parte.

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento (já lidos) | os 40 até a v0.26 |
| Conferência (nunca lidos) | `news-fifteenth` e `science-2014`, 120 textos cada |
| Conferência dirigida (nunca lida) | `mixed-quotes`: 60 notícias; `cross-quotes`: até 40 notícias e 40 passagens do Wikisource |

A regra está em `scripts/v027_build_conference_corpora.py`, no mesmo commit. Os dirigidos dizem se a regra funciona, e não com que frequência o caso ocorre. Nada disso é o holdout independente da 1.0.

**Leitura antes da medida.** Nos conjuntos novos, o instrumento lista as citações quebradas, eu leio cada uma e registro as que não são citação, com o hash da lista, **antes** de medir qualquer versão. O instrumento tem leitura própria das aspas, a mesma para as duas versões.

## Critérios

No desenvolvimento e depois na conferência, uma vez, código congelado contra o novo. Medidas: `scripts/experiments/v027_quotes.py` (citações quebradas) e `v026_quotes.py` (as outras).

1. **Misturadas:** cada tipo de mudança com 20 casos ou mais é apontado como mudança de citação em 95% deles ou mais.
2. **Entre parágrafos:** o mesmo, em 80% ou mais. A regra é cautelosa de propósito.
3. **Aspa esquecida:** a prosa não é protegida. Nos conjuntos não dirigidos, nenhuma junção falsa; no dirigido, no máximo uma em cada dez.
4. **Controles:** texto igual, aspas consertadas e parágrafos unidos não geram alerta de citação. Com uma palavra tirada da prosa logo depois da citação, os alertas de citação não aumentam. Leio todo alerta.
5. **Citações comuns, curtas e longas:** nenhum tipo cai. Leio toda diferença.
6. **R9:** nenhuma linha perdida.
7. **O que a v0.25 ganhou:** nenhuma citação alterada pelo PROOFREAD; sinais e erros injetados só mudam dentro de uma citação quebrada.

**Se o 2 ou o 3 falhar, só a T3b fica fora da candidata. Se qualquer outro falhar, fica fora a parte que o causou.** Nenhum ajuste depois da conferência.

## Parada

Depois da conferência, a rodada fecha. A tag e a pre-release dependem da confirmação do mantenedor, e a v0.28 não abre sozinha.

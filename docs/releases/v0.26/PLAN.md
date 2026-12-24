# Plano congelado da v0.26 (T2)

Fixado antes de qualquer correção e antes de qualquer leitura do décimo terceiro conjunto. O commit deste plano é o **código congelado**.

## O que foi visto

A [SKILL](../../../SKILL.md) promete que citações não mudam. O `compare` só reconhece citação de até 300 caracteres. Nos 4.055 textos já lidos há 5.344 citações, e 372 (7%) são mais longas que isso, em 274 textos. Quase todas são falas em notícia. Uma mudança por vez, em cinco conjuntos já lidos:

| Mudança dentro da citação | Curta: apontada | Longa: apontada |
|---|---|---|
| palavra apagada | 197 de 198 | 3 de 51 |
| palavra trocada | 197 de 198 | 0 de 51 |
| acento tirado | 165 de 166 | 0 de 51 |
| vírgula tirada | 89 de 90 | 0 de 50 |
| aspas tiradas | 198 de 198 | 1 de 51 |

Na maior parte dos casos longos não sai **nenhum** alerta.

## Causas

1. **O limite.** O padrão de citação do `extract` para em 300 caracteres. Existe para que uma aspa reta solta não proteja meio texto.
2. **O desalinhamento.** Com aspas retas, a citação longa não reconhecida faz o padrão recomeçar na aspa que a fecha. A ferramenta passa a proteger a prosa entre duas citações, e não as citações curtas seguintes. É o que explica a única curta perdida.
3. **A grafia repetida.** `_quote_form_issues` guarda uma só grafia por citação. Se o texto cita a mesma frase duas vezes com grafias diferentes, qualquer edição fora dela gera alerta grave falso.

## Mudança (T3)

- O `extract` passa a usar a definição de citação da v0.25 (`spans.quotations`): da marca que abre até a que fecha, dentro do parágrafo; aspas retas aos pares quando o parágrafo tem número par delas; senão, o padrão antigo com o limite. O bloco `>` continua como está.
- `_quote_form_issues` compara cada citação com todas as grafias que a origem tem dela.

Consequência aceita: números, datas e nomes dentro de uma citação longa passam a ser protegidos pela citação inteira, como já acontece nas curtas, e não um a um.

Teste vermelho antes da correção, no máximo duas tentativas.

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento (já lidos) | os 37 até a v0.25 |
| Conferência (nunca lidos) | `news-fourteenth` e `science-2025d`, 120 textos cada |
| Conferência dirigida (nunca lida) | `long-quotes`: 60 notícias com uma citação de mais de 300 caracteres, escolhidas pela forma |

A regra está em `scripts/v026_build_conference_corpora.py`, no mesmo commit. O conjunto dirigido diz se a regra funciona, e não com que frequência o caso ocorre. Nada disso é o holdout independente da 1.0.

## Critérios

No desenvolvimento e depois na conferência, uma vez, código congelado contra o novo. Medida: `scripts/experiments/v026_quotes.py`.

1. **Citação longa:** cada tipo de mudança com 20 casos ou mais é apontado como mudança de citação em 95% deles ou mais. Leio todo caso perdido.
2. **Citação curta:** nenhum tipo cai.
3. **Controles:** texto igual, aspas de outro desenho e linhas unidas não geram nenhum alerta de citação. Com uma palavra apagada **fora** da citação, os alertas de citação não aumentam, e leio todo caso em que o resultado muda.
4. **R9:** nenhuma linha perdida.
5. **O que a v0.25 ganhou:** no PROOFREAD, nenhuma citação alterada e nenhuma correção devida perdida em relação ao congelado; erros injetados e sinais publicados idênticos.

**Se algum critério falhar, a correção não entra na candidata.** Nenhum ajuste depois da conferência.

## Parada

Depois da conferência, a rodada fecha. A tag e a pre-release dependem da confirmação do mantenedor, e a v0.27 não abre sozinha.

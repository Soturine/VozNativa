# Plano congelado da v0.30 (T2)

Fixado em 25/12/2026, antes de qualquer correção e antes de abrir a metade de conferência. O commit deste plano é o **código congelado**; em `voznativa/` ele é o da `0.29.0rc1`.

## O problema

O PROOFREAD apaga sozinho a segunda de duas palavras iguais seguidas. Até aqui a regra foi medida com repetição posta por script, em que apagar é sempre o certo. Em texto publicado há repetição correta, e o PROOFREAD a estraga:

| Texto publicado | Depois do PROOFREAD |
|---|---|
| *Cerambyx cerdo cerdo* é uma subespécie | Cerambyx cerdo é uma subespécie |
| alíneas a), b), d) e e) do número anterior | alíneas a), b), d) e) do número anterior |
| seguravam cada uma uma taça | seguravam cada uma taça |
| Sun Xue'e e o mestre | Sun Xue'e o mestre |

A metade de desenvolvimento dos dumps (78.202 páginas do Wikinotícias, do Wikisource e de uma parte da Wikipédia) tem 1.230 correções automáticas desse tipo. Li quase todas. Cerca de um quinto estraga texto certo, e mais da metade desses casos são nomes de subespécie.

## Mudança (T3)

A repetição deixa de ser corrigida sozinha quando há sinal de que é intencional:

1. **Nome científico:** palavra sem acento, que não é gramatical nem tem cara de verbo, logo depois de uma palavra com maiúscula ou de uma abreviatura ("A. sexdens sexdens"). Vira sugestão.
2. **Pedaço de palavra:** o que vem antes é apóstrofo, hífen não separável, hífen opcional ou ponto de abreviatura colado ("Xue'e e", "V. Ex.a a"). Não é repetição.
3. **Letra de lista:** "d) e e)", "c, d e e", "planetas e e f". Não é repetição.
4. **"cada um um", "cada uma uma".** Não é repetição.
5. **Vocábulo sem sentido ou estrangeiro:** palavra de duas letras que não é do português, outro alfabeto, palavra com k, w ou y, e uma lista curta de reduplicações ("assim assim", "shabu shabu", "quarto quarto"). Vira sugestão ou nada.
6. **A mesma repetição mais de uma vez no texto**, quando a palavra não é gramatical: refrão ou nome. Vira sugestão.

Nenhuma repetição que hoje não é corrigida passa a ser. Teste vermelho antes; no máximo duas tentativas.

## Conjuntos

| Papel | Conjunto |
|---|---|
| Desenvolvimento | a metade `dev` dos três dumps e todos os conjuntos já lidos, até a v0.29 |
| Conferência (nunca lida) | a metade `conf`: páginas sorteadas pelo hash do número, sem as dos manifestos anteriores |

A divisão e a busca estão em `scripts/experiments/v030_doubled.py`, no mesmo commit. O texto é o da página sem a marcação, com dois parágrafos de cada lado. Nada disso é o holdout independente da 1.0.

**Leitura antes da medida:** leio toda correção automática que o código congelado faz na metade `conf` e registro, com o hash da lista, as que estragam texto certo. Só depois rodo o código novo. "Estraga" quer dizer que as duas palavras são do texto. Na dúvida, conta como deslize.

## Critérios

Uma vez, código congelado contra o novo, na metade `conf`:

1. **Texto certo:** das repetições que são do texto, 90% ou mais deixam de ser corrigidas sozinhas.
2. **Deslizes:** dos deslizes que o código congelado corrige, 97% ou mais continuam corrigidos.
3. **Precisão:** das correções que o código novo ainda faz, no máximo 2% estragam texto certo.
4. **Nada novo:** nenhuma repetição que o congelado não corrigia passa a ser corrigida.
5. **Conjuntos já lidos:** nenhum tipo de erro injetado cai em percepção, exceto a repetição, que pode virar sugestão nos casos acima; R9 sem linha perdida.

Publico os números por site. **Se qualquer critério falhar, a mudança sai da versão.** Nenhum ajuste depois da conferência.

## Parada

Se passar: qualificação local com o pacote, CI manual, merge, tag, pre-release e página. Se não passar: merge só do registro, sem versão.

# Auditoria da v0.62

"O ministro da Fazenda, Rui Prado", quando a ministra é Ana Couto e o Rui é o prefeito. Todos os nomes estão no original, e por isso o `compare` quase nunca dizia nada.

## O que muda para quem usa

A página de conferência ganha uma pergunta: *no original, "ministro da Fazenda" não é Rui Prado, e sim Ana Couto*. Ela vem no começo da lista.

É pergunta, não reprovação. Só aparece para pessoas, e só quando o original mostra que são pessoas.

## Resultado

Em 226 textos novos, escritos por sessões reais a partir de artigos nunca usados ([PLAN](PLAN.md#resultado-passou)):

| | 0.61 | 0.62 |
|---|---|---|
| duas pessoas trocadas entre si, e apontadas | 38 de 155 | **95 de 155** |
| texto sem troca que recebe a pergunta | — | nenhum |
| texto que passa a reprovar ou deixa de reprovar | — | nenhum |

A mesma ideia tinha falhado duas vezes na [v0.60](../v0.60/PLAN.md), por perguntar errado em 2% dos textos novos. Lá ela valia para qualquer nome com maiúscula. Aqui, só para pessoas.

## Revisão cega

O pacote para pessoas avaliarem a Skill sem saber qual texto é dela passou de 18 para 36 pares ([HUMAN_REVIEW](HUMAN_REVIEW.md)). Falta quem responda.

## Limites

- Quatro em cada dez trocas de pessoas ainda passam sem aviso. Confira nomes e cargos lendo.
- Troca de órgãos e de lugares continua como na v0.61: parte passa sem aviso.
- As trocas foram plantadas por programa. Quantas um modelo comete sozinho, isto não mede.
- Quem leu as perguntas no desenvolvimento foi quem escreveu a regra.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

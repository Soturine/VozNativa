# Auditoria da v0.43

As sessões reais da v0.42 mostraram dois defeitos no uso da Skill: o host barrava os comandos dela, e texto pedido como curto saía longo. Os dois foram corrigidos. Reprovou na primeira conferência e passou na segunda.

## O que muda para quem usa

| Situação | Antes | Agora |
|---|---|---|
| a Skill roda uma conferência | quase metade das sessões tinha comando barrado; com uma pessoa na frente, isso vira pedido de autorização | cada comando roda sozinho, e o host aceita |
| "manda um recado curto sobre isto" | 134 palavras em média, às vezes 189 | 85 em média, no máximo 123 |
| "corrige este texto" | podia trocar palavra certa por outra | a instrução é mexer só no que quebra uma regra; gosto vai na resposta |

O motor não mudou: só o `SKILL.md`.

## Resultado

Sessões reais (`haiku`, Claude Code), 64 textos públicos novos, uma sessão por versão. Plano, critérios e textos foram para o repositório antes da primeira sessão ([PLAN](PLAN.md)).

| | 0.42 | 0.43 |
|---|---|---|
| sessões com comando barrado | 30 de 64 | **0** |
| comandos por sessão | 3,0 | **1,9** |
| palavras num texto pedido como curto | 134 | **85** |
| preferência do juiz no texto curto (12 empates) | 0 | **12** |
| textos com erro real | 1 de 40 | 1 de 40 |
| erros plantados corrigidos | 92 de 96 | 92 de 96 |

## Por que os comandos eram barrados

A causa era nossa. O `SKILL.md` mandava agir pelo código de saída, e o agente escrevia `...; echo "EXIT=$?"`. O host libera um comando simples, não um composto. O resultado já estava no `status` do JSON.

## Por que a primeira reprovou

No pedido de corrigir, a versão nova mexeu em 68 trechos que não eram erro, contra 51 da antiga, e o limite era 4 a mais. A segunda tentativa ganhou a regra "Sem erro, sem troca" e textos novos: 33 contra 37. É empate, não melhora provada.

## "Corrija os erros" não era defeito

A v0.42 deixou essa dúvida na fila. Com 64 erros plantados, o modelo sozinho corrigiu os 64 e mexeu em outros 43 trechos; a Skill corrigiu 61 e mexeu em 14. Os que ela deixa estão em falas citadas, e ela avisa. O juiz preferia quem mexia mais.

## Limites

- Um modelo e um host. Outro host pode ter outra regra de permissão.
- O limite de três frases corta detalhe. Quem quer mais diz o tamanho, e ele vale.
- Quem fez a mudança escreveu os pedidos e classificou a folha, sem ver a versão. Não houve revisão humana independente.
- O tempo por sessão quase não mudou: 47 segundos contra 50.

## Achado para a próxima

Ao corrigir "julho de de 2020", o `compare` acusou duas falhas críticas, como se a data tivesse mudado. A Skill entregou o texto certo com um aviso errado.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

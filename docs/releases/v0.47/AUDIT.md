# Auditoria da v0.47

Quando a pessoa pede um resumo ou um e-mail curto, o `compare` reprova menos textos certos. É o defeito que a [v0.46](../v0.46/AUDIT.md) tentou resolver e não conseguiu.

## O que muda para quem usa

| Na fonte | No texto curto | Antes | Agora |
|---|---|---|---|
| "Estamos ofertando 1.500 doses", entre aspas | o estado oferta 1.500 doses | falha: "não está na fonte" | pergunta: "está na fonte só dentro de uma citação" |
| "São Paulo" | "SP" | nome novo, e cada corte vira falha | pergunta; os cortes também |
| nada | "[Cargo]" | nome novo, e cada corte vira falha | aviso de lacuna a preencher |
| "1 de janeiro" | "1º de janeiro" | falha: outra data | a mesma data |
| dez nomes, que o resumo deixou de fora | um número novo | dez falhas, mais a do número | uma falha, a do número, e dez perguntas |
| "9 milhões" | "10 milhões" | pergunta: arredondamento | **falha** |

Nome que a fonte não tem de forma nenhuma continua reprovando o texto inteiro.

## Resultado

Plano, critérios e código foram para o repositório antes do sorteio ([PLAN](PLAN.md)). São 160 notícias que nenhuma rodada tinha usado, com uma sessão real da Skill em cada uma e oito pedidos inéditos.

| | 0.45 | 0.47 |
|---|---|---|
| textos encurtados reprovados (159) | 61 | **42** |
| falhas apontadas neles | 608 | **212** |
| textos reprovados só na nova | — | **0** |
| alterações plantadas que deixaram de ser pegas (627) | — | **0** |
| valores e nomes liberados que não dizem o mesmo que a fonte (49 lidos) | — | **0** |
| tempo de 60 comparações comuns | 1,06 s | 1,08 s |

## Foram quatro tentativas

Duas na v0.46 e duas aqui. A primeira desta rodada foi melhor nos números (62 → 37) e reprovou: duas alterações plantadas escaparam, "9 milhões" → "10 milhões" e uma troca entre dois valores da mesma fonte. As duas foram corrigidas, e a conferência foi refeita com outras 160 notícias. Os limites foram os mesmos nas quatro.

## Limites

- **42 de 159 textos ainda reprovam.** Uma parte tem erro de verdade. Outra são alertas de causa, negação e modo ("deve", "pode") que o corte provoca sozinho. Não separei as duas partes nesta rodada.
- Sem pedido de corte (`--shorten-request`), deixar um valor de fora continua sendo falha, como deve ser.
- Um valor certo ligado ao fato errado pode virar pergunta em vez de falha, se as palavras em volta forem parecidas.
- As alterações plantadas são simples: um número, um dia, um nome.
- São só notícias, com um único modelo escrevendo os textos.
- Quem leu os valores foi quem escreveu a regra.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

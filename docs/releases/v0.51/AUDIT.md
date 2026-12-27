# Auditoria da v0.51

Um resumo certo deixa de ser reprovado por causa de um "não", um "pode" ou um "devido a" que saiu junto com o trecho cortado.

## O que muda para quem usa

- **Com corte pedido** (`compare --shorten-request`), o `compare` olha a que cada uma dessas palavras se refere. Se ela saiu com o que qualificava, ou veio de outra frase do original, o texto não é mais reprovado por isso: o ponto vai para CONFERIR. "Não pode viajar" → "pode viajar" continua reprovado.
- **Palavras parecidas que dizem coisas diferentes** são apontadas, com ou sem corte: "ratificou" e "retificou", "iminente" e "eminente", "de encontro a" e "ao encontro de". São 17 pares, e o aviso só pede para conferir.

Sem pedido de corte, o resto não muda.

## Resultado

Plano, critérios e código foram para o repositório antes do sorteio ([PLAN](PLAN.md)). São 160 notícias que nenhuma rodada tinha usado, com um resumo e um e-mail de cada uma, escritos em sessões reais pela Skill da 0.50.

| | 0.50 | 0.51 |
|---|---|---|
| resumos e e-mails reprovados (232) | 49 | **44** |
| mudanças de sentido plantadas que deixam de ser acusadas (870) | — | 3 |
| textos reprovados sem pedido de corte (319) | 232 | 232 |
| tempo do `compare` | 11,3 s | 12,6 s |

**O ganho é pequeno: 5 textos em 49.** No desenvolvimento tinham sido 34 em 178. Passou no limite do critério 1 e no limite das alterações escritas pelo modelo.

## Limites

- **A regra perde a negação da própria ligação de causa**: "está ligado a" → "não tem relação com" vira só CONFERIR. É o primeiro ponto a consertar aqui.
- Em 10 textos alterados, a versão anterior reprovava por sorte, por um alarme falso, e a nova só pede para conferir.
- As falhas que sobram em resumos são quase todas de número, nome e citação.
- Nenhuma das duas versões pega tudo: das 150 mentiras escritas pelo modelo, a antiga acusou 51.
- O `compare` ficou 11% mais lento em textos encurtados.
- São só notícias, um único modelo conduziu as sessões, e quem leu as falhas foi quem escreveu a regra.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

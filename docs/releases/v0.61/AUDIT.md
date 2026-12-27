# Auditoria da v0.61

"Um rapaz de **2** anos foi baleado." Ele tem 21, e o 2 é de outra frase do original. Como os dois números existem no original, o `compare` não dizia nada sobre o 2.

## O que muda para quem usa

A página ganha uma pergunta: *o original tem "21" junto dessas palavras, e aqui está "2"*. Ela vem no começo da lista do que conferir. Vale também para placar: "venceu por 3 a 2", quando o original só tem "3 a 1".

É pergunta, não reprovação. O texto pode estar certo, e só quem lê sabe.

## Resultado

Em resumos nunca usados para esta regra ([PLAN](PLAN.md#resultado-passou)):

| erro plantado | 0.59 aponta | 0.61 aponta |
|---|---|---|
| um número no lugar de outro do original | 348 de 510 | **409 de 510** |
| dois números trocados entre si | 1.192 de 1.439 | **1.276 de 1.439** |
| placar com um gol a mais | 7 de 10 | **10 de 10** |

Em 1.432 textos sem erro plantado, a pergunta apareceu em 9. Nenhum texto passa a reprovar nem deixa de reprovar.

## A v0.60, que ficou no caminho

A mesma ideia para nomes ("o prefeito é Rui Prado, e não Davi Moura") falhou em duas conferências e não entrou ([v0.60](../v0.60/AUDIT.md)). **Duas pessoas trocadas entre si num resumo ainda passam sem aviso em dois de cada três casos.** Confira nomes e cargos lendo.

## Limites

- Um em cada cinco números postos no lugar de outro ainda passa sem que o programa aponte qual.
- Número por extenso só é lido no placar.
- Os erros foram plantados por programa. Quantos um modelo comete sozinho, isto não mede.
- Quem leu as perguntas foi quem escreveu a regra.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

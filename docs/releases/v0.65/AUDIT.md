# Auditoria da v0.65

Escrevi 86 frases inventadas com erros comuns de quem escreve em português. O programa apontava 9. Os que mais passavam são palavras que existem, postas no lugar de outra parecida: um corretor ortográfico também não os vê.

## O que muda para quem usa

O `diagnose` passa a sugerir:

| no texto | sugestão |
|---|---|
| O projeto **esta** sendo revisto. | está |
| Você pode **esta** enganado. | estar |
| Liguei cedo, **mais** ele não atendeu. | mas |
| Isso não **e** verdade. | é |
| O preço não tem nada **haver** com o clima. | a ver |
| O livro **trás** uma receita. | traz |
| **Concerteza** ele vem. | Com certeza |
| Saiu cedo **afim** de pegar o ônibus. | a fim |
| Os documentos **está** na gaveta. | estão |
| Os moradores da vila **tem** um poço. | têm |

Também "derrepente", "apartir de", "encima de" e "interviu". Nada muda sozinho: são sugestões, e quem escreve decide. Num livro antigo, "afim de" e "olhou para traz" ficam como estão: era a escrita da época.

Duas mudanças no `compare`:

- "ocasionados por", "gerados por" e "decorrentes de" contam como causa. Antes, só o singular contava.
- a primeira palavra depois da marca de uma lista ou de uma resposta ("*Concerteza", "::Derrepente") não é mais tomada por nome.

## Resultado

Li 379 achados desses oito tipos em páginas da Wikipédia que nenhuma rodada tinha lido para estas regras: **368 certos** ([PLAN](PLAN.md#resultado-da-segunda-tentativa-oito-tipos-passaram-um-saiu)). O pior tipo tem 7% de erro.

É a segunda tentativa. Na primeira, `esta_estar` errou 12% e `plural_accent`, 11%.

Um nono tipo, "foram vendido", errou 12,5% na segunda e **saiu do programa**. Volta à fila (N32).

Apliquei também cada forma oferecida, em 17.663 parágrafos que as regras nunca tinham visto. Em 2.983 formas, o `compare` não reprovou nenhuma fora de citação. Dentro de aspas ele reprova qualquer troca, de propósito.

O `diagnose` leva 1,5% a mais.

## Limites

- **`verb_agreement` e `plural_accent` veem pouco**: 26 e 38 de 150 descuidos postos de propósito. Só acusam com o sujeito junto do verbo ou a poucas palavras claras dele.
- "Mais" por "mas" só é visto antes de palavras como "não", "ele", "isso", "foi" e "é". Em "a loja abriu, mais o dono não veio", ele cala.
- "Trás" por "traz" pede um artigo ou outra palavra clara depois. "O livro trás três receitas" passa.
- "Esta" ainda erra em frases como "tão comuns como esta mencionada".
- Quem leu os achados foi quem escreveu as regras.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

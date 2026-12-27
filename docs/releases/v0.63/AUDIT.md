# Auditoria da v0.63

O original diz "8 outubro de 2008", o resumo diz "8 de outubro de 2008", e o `compare` reprovava: a data "não está no original". Está. Quem recebia esse aviso ia consertar o que estava certo.

## O que muda para quem usa

O mesmo valor, escrito de outro jeito, não reprova mais o texto:

| no original | no texto |
|---|---|
| 8 outubro de 2008 | 8 de outubro de 2008 |
| 1 175 casos | 1.175 casos |
| setembro/2024 | setembro de 2024 |
| 500,000 pessoas | 500.000 pessoas |

Quando o original só tem as partes, vira pergunta. É o caso de "agosto de 2024", se o original traz "agosto" numa frase e "2024" em outra.

Valor que ninguém escreveu continua reprovando. Unidade trocada também: "512 MB" não passa por "512 GB".

## Resultado

Em 366 textos novos, escritos por sessões reais a partir de artigos nunca usados ([PLAN](PLAN.md#resultado-da-segunda-tentativa-passou)):

| | 0.62 | 0.63 |
|---|---|---|
| textos que reprovam | 50 | **41** |
| número, unidade ou data inventados que reprovam | 1.279 | 1.277 |
| valor aceito que estava errado | — | nenhum em 49 |

É a segunda tentativa. A primeira comparava a frase inteira e deixava passar um número no lugar de outro da mesma frase.

## Limites

- "23,3/100.000", escrito como "23,3 por 100 mil", ainda reprova. Estava nos exemplos do plano e ficou sem solução.
- Li só 49 valores aceitos, e quem leu foi quem escreveu a regra.
- Ainda reprovam textos certos: 41 de 366 é o total, e parte deles não tem erro nenhum. As causas que restam são muitas e pequenas; cinco ideias para elas foram [medidas e recusadas](PLAN.md#o-que-foi-medido-e-recusado).
- Os erros foram plantados por programa. Quantos um modelo comete sozinho, isto não mede.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

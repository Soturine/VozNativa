# Auditoria da v0.57

Quatro erros comuns em trabalho de estudante que o `diagnose` não via. Testei vinte frases inventadas, e ele só apontava duas.

## O que muda para quem usa

| No texto | O que ele faz agora |
|---|---|
| "devido as chuvas", "devido o mau tempo" | corrige para "às", "ao" |
| "a dois anos atrás" | sugere "há" |
| "os mesmo artigos" | sugere "mesmos" |
| "existe muitos motivos" | sugere "existem" |

A correção de "devido" só é automática fora do registro informal. Dentro de citação, nada muda. Perto de grafia antiga, ou num texto todo entre aspas, ela vira sugestão.

## Resultado

Li 475 achados em parágrafos da Wikipédia que nenhuma rodada tinha lido para estas regras ([PLAN](PLAN.md#segunda-conferência-passou-sem-o-particípio)).

| regra | errados | lidos | limite |
|---|---|---|---|
| "devido as", corrigido sozinho | 1 | 110 | 2% |
| "devido as", só sugerido | 0 | 10 | 10% |
| "a dois anos atrás" | 1 | 81 | 10% |
| "os mesmo artigos" | 1 | 120 | 10% |
| "existe muitos" | 1 | 71 | 10% |

O `compare` não reprovou nenhum dos 595 parágrafos corrigidos. Em 5.952 textos publicados, houve 15 achados novos, todos certos.

## O que reprovou

- **O particípio** ("uma vez definida as rotas") errou 9 de 71 na primeira conferência e 12 de 83 na segunda. Saiu do programa.
- **A primeira versão de "devido as"** errou 3 de 116, acima do limite de 2%. A causa foi lida e corrigida, e outros textos decidiram.

## Limites

- Medi se o que ele aponta está certo. Não medi quantos desses erros ele deixa passar.
- Os textos vêm de wikis, e quem leu os achados foi quem escreveu a regra.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

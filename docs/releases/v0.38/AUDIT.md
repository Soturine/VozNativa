# Auditoria da v0.38

A rodada tinha um alvo: o aviso de concordância de plural ("os livro"), que também aparece em texto certo ("a guia os abriga"). **As duas tentativas foram reprovadas e nada entra no produto.** O código continua o da `0.37.0rc1`.

Os planos ([PLAN](PLAN.md), [PLAN_2](PLAN_2.md)) foram registrados antes da regra, a regra antes de abrir as fontes e os rótulos antes de contar. A evidência bruta fica em `../v012-integral-evidence/v038-*`.

## Resultado

| Critério | Limite | Primeira (`d8ea2ac`) | Segunda (`cf7188b`) |
|---|---|---|---|
| 1. falsos que somem, artigos | 75% | **91 de 127 (71,7%)** | 101 de 114 (88,6%) |
| 2. falsos que somem, conversa | 60% | **15 de 27 (55,6%)** | 48 de 56 (85,7%) |
| 3. certos que continuam | 97% | **185 de 193 (95,9%)** | **214 de 221 (96,8%)** |
| 4. mantidos que estão certos | 85% | **115 de 140 (82,1%)** | 127 de 140 (90,7%) |
| 5. avisos novos ou outra mudança | nenhum | nenhum | nenhum |
| 6. deslizes injetados que se perdem, em 349 | nenhum | **15** | nenhum |

Em negrito, o que reprovou. R9 sem linha perdida nas duas (4.687 certas e 4 erradas, antes e depois).

**A segunda reprovou por um aviso:** com 215 de 221 o critério 3 estaria cumprido. O limite foi escrito antes e vale como está. O plano não previa terceira tentativa.

## Os sete avisos certos perdidos

Cinco estão entre os 16 que marquei como dúvida, e na dúvida o aviso conta como certo: "Aos sair", "dos chai", "dos preste João", "dos best seller" e "as piadinhasm". Os outros dois são erros claros: "quaisquer armar nucleares" e "muitos dança".

Contando as dúvidas como erradas, o critério 3 daria 203 de 205 (99,0%). Essa conta foi feita depois e não muda a decisão.

## O que se aprendeu

- **Lista escrita de cabeça não serve.** Na primeira tentativa, "os ataque" e "as conta" passavam por verbo.
- **Contar o uso separa bem.** Nos avisos já lidos, 175 dos 193 certos têm o plural visto três ou mais vezes no gênero do determinante, contra 23 dos 154 falsos.
- **O gênero decide.** "As ajudas" existe e "os ajudas" não. Por isso "os ajuda" é verbo, e "muitas ajuda" é erro.
- **O critério 3 mede também a dúvida do leitor.** Com um limite de 97% e a dúvida contada a favor do aviso, a leitura pesa tanto quanto a regra. O próximo plano deve separar as duas contas antes de medir.

## Decisão que cabe ao mantenedor

O aviso nunca muda o texto: só sugere. Os caminhos são dois:

| Caminho | O que acontece |
|---|---|
| deixar como está | 170 dos 391 avisos lidos na segunda conferência são falsos |
| adotar a regra de `cf7188b` | somem 149 dos 170 falsos sorteados e 7 dos 221 certos |

> **Decidido em 26/12/2026:** o mantenedor adotou a regra de `cf7188b`, sabendo que ela reprovou no critério 3 por um aviso. Entra na [v0.40](../v0.40/PLAN.md). O resultado acima não muda: a conferência continua reprovada.

Recomendo adotar. Não faço isso sozinho, porque seria baixar um critério depois de ver o resultado.

## O que esta rodada não prova

Quem leu e rotulou foi o agente que escreveu a regra: é avaliação exploratória, não revisão independente. A lista não mostrava o que cada versão fazia, mas o leitor conhecia a regra. As fontes são todas da Wikipédia em português, e as contagens também. Não houve revisão humana.

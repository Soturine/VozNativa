# Auditoria da v0.36

O `diagnose` avisava que "para mim" antes de infinitivo pede "para eu", e quase sempre errava: em "é difícil **para mim** aceitar" não há nada a corrigir. **A mudança entra na versão**, na segunda tentativa. A primeira reprovou em um critério.

O [plano](PLAN.md) foi fixado em `86e16e5`, o código em `2afc031` e a leitura em `2fa63b4` ([rótulos](../../../evals/v036/LABELS.json)), nesta ordem. A segunda tentativa, com [plano próprio](PLAN_2.md), é `a0714d5`, e a leitura dela, `7c6e9cc` ([rótulos](../../../evals/v036/LABELS_2.json)). A evidência bruta fica em `../v012-integral-evidence/v036-*`, com selo de hashes.

## O que muda para quem usa

| Frase | Antes | Agora |
|---|---|---|
| "O gerente mandou o contrato para mim assinar." | aviso | aviso |
| "É difícil para mim aceitar essa proposta." | aviso | nada |
| "Para mim apagar o aviso é um absurdo." | aviso | nada |
| "Envie o arquivo para mim por e-mail." | aviso | nada |

O aviso continua sendo só sugestão. Nenhum texto muda sozinho por causa dele, nem antes nem agora.

## As duas conferências

As fontes são da Wikipédia de 01/12/2026: artigos e páginas de discussão, sem página em comum entre as duas conferências nem leitura anterior para este aviso. A lista veio misturada, sem dizer o que o código novo mantém, e foi lida inteira antes de qualquer contagem: 222 avisos na primeira, 242 na segunda.

| Critério | Limite | Primeira | Segunda |
|---|---|---|---|
| 1. artigos: falsos que somem | 95% | 20 de 22 (90,9%), **reprovado** | 79 de 81 (97,5%) |
| 2. conversa: falsos que somem | 90% | 112 de 122 (91,8%) | 94 de 95 (98,9%) |
| 3. certos que continuam | 50% | 60 de 78 (76,9%) | 52 de 66 (78,8%) |
| 4. mantidos lidos que estão certos | 75% | 52 de 62 (83,9%) | 52 de 55 (94,5%) |
| 5. avisos novos, ou outra mudança no diagnóstico | nenhum | nenhum | nenhum |
| 6. dez conjuntos já lidos | nenhum tipo deixa de ser apontado; R9 sem perda | cumprido | cumprido (R9: 4.691 linhas, nenhuma perdida) |

**O que reprovou a primeira:** "é **muito engraçado** para mim ver" e "era **muito arriscado** para mim". A regra tomava toda palavra em -ado e -ido por particípio. A causa foi corrigida, e a segunda conferência usou páginas que ninguém tinha aberto para este aviso.

## Um limite mais baixo que o da v0.34

Na [v0.34](../v0.34/AUDIT.md), a mesma ideia tinha de manter 80% dos avisos certos. Aqui o mínimo foi 50%, fixado no plano antes de abrir as fontes, porque parte dos certos tem a mesma forma dos falsos. **O resultado, 78,8%, não alcançaria o limite antigo.**

## O custo aceito

- **Um em cada cinco avisos certos se perde** (14 de 66). Quase sempre é o deslize em começo de oração, "**para mim fazer** isso, preciso de ajuda", que tem a forma da opinião.
- **Em artigos, quase não sobra aviso.** Dos 8 certos lidos, 2 continuam; dos 4 mantidos, 2 estão certos. São poucos para concluir, e o critério 3 era sobre a soma.

## O que esta rodada não prova

Quem leu e rotulou os avisos foi o agente que escreveu o código. Na dúvida, contou como certo: 7 vezes na primeira conferência e 10 na segunda. Todo o texto vem da Wikipédia. Não houve revisão humana, e a 1.0 continua dependendo de H1 e H2.

# Auditoria da v0.35

A rodada adota duas escolhas de produto que as rodadas anteriores deixaram para o mantenedor: a palavra repetida passa a ser só sugerida, e o aviso de "Tem" no lugar de "Há" só aparece com sinal claro. **As duas entram na versão.** A primeira precisou de uma segunda tentativa.

O [plano](PLAN.md) foi fixado em `9cb0855`, o código em `50a093f` e a leitura em `b1101fa` ([rótulos](../../../evals/v035/LABELS.json)), nesta ordem. A segunda tentativa, com [plano próprio](PLAN_2.md), é `33a3a26`. A evidência bruta fica em `../v012-integral-evidence/v035-*`, com selo de hashes.

## O que muda para quem usa

- **Palavra repetida.** "Envie para o o cliente" não é mais corrigido sozinho. O `diagnose` sugere, e o PROOFREAD devolve a repetição em `left_to_a_person`, na mensagem do resultado e, com `--text-only`, na saída de erro. O motivo está medido na [v0.30](../v0.30/AUDIT.md) e na [v0.31](../v0.31/AUDIT.md): em página publicada, um terço dessas correções estragava texto certo.
- **"Tem" por "há".** "Tem três filhos." não recebe mais aviso. "Tem gente que prefere o trem." e "Tem alguém aí?" recebem.

## Primeira conferência

Uma vez, código congelado contra o novo, em 46.435 parágrafos que ninguém tinha aberto para estas regras: Wikipédia e páginas de projeto de seis sites irmãos.

| Critério | Limite | Resultado | |
|---|---|---|---|
| 1. palavra repetida corrigida sozinha | nenhuma | 11.262 → 0 | cumprido |
| 2. repetições apontadas | as mesmas | 12.107, as mesmas | cumprido |
| 3. "ter", artigos: falsos que somem | 97% | 147 de 148 (99,3%) | cumprido |
| 4. "ter", conversa: falsos que somem | 90% | 18 de 18 | cumprido |
| 5. "ter": mantidos que estão certos | 75% | 30 de 38 (78,9%) | cumprido |
| 6. "ter": avisos novos | nenhum | nenhum | cumprido |
| 7. qualquer outra mudança | nenhuma | 1 parágrafo | **reprovado** |

**O que o critério 7 achou:** "Mas **à à partir** do século XVI" saía "à partir" e passou a sair "à **a** partir". A repetição esperava uma pessoa, e a correção da crase mexia nela mesmo assim. "Fazem fazem dois anos" tinha o mesmo defeito.

O aviso de "ter" cumpriu os critérios dele e ficou. A palavra repetida voltou para a segunda tentativa.

## Segunda conferência, só da palavra repetida

Agora nenhuma correção automática toca uma repetição que espera uma pessoa. Fontes novas: a primeira parte da Wikipédia e a metade reservada dos livros do Project Gutenberg, 5.099 parágrafos.

| Critério | Limite | Resultado |
|---|---|---|
| 1. palavra repetida corrigida sozinha | nenhuma | 2.082 → 0 |
| 2. repetições que deixam de ser apontadas, ou novas | nenhuma | nenhuma |
| 3. correções automáticas que tocam uma repetição | nenhuma | nenhuma |
| 4. qualquer outra mudança | nenhuma | nenhuma |
| 5. dez conjuntos já lidos | nenhum tipo deixa de ser apontado; R9 sem perda | cumprido (R9: 4.691 linhas, nenhuma perdida) |

**Limite desta conferência:** nenhum dos parágrafos tinha uma repetição tocada por outra correção. Que o defeito sumiu está provado no parágrafo que reprovou a primeira e em seis testes, não em texto novo.

## O custo aceito

- **Todo deslize de repetição espera uma pessoa.** É a troca que o mantenedor escolheu.
- **Avisos certos de "ter" se perdem.** Dos 37 certos sorteados, 10 continuam. Sobram 39 avisos dos 14.060 que o código anterior dava nestas fontes.
- **Em artigos, a precisão do que resta é menor:** 21 de 29 (72,4%). Em conversa, 9 de 9. O critério era sobre a soma, e passou por pouco.

## A página se publica sozinha

Pedido do mantenedor durante a rodada. Todo push na `main` que mexa no que a página mostra gera os dados dela a partir daquela revisão, confere e publica. Se a conferência falhar, fica no ar a versão anterior. A versão, as demonstrações, a contagem de comandos e testes e a tabela de resultados saem do projeto. A regra que proíbe fluxo automático ganhou só essa exceção, presa à `main` e a caminhos nomeados. Um teste reprova a versão se README, Skill, CHANGELOG, ROADMAP ou o índice dos documentos ficar para trás. O texto corrido desses arquivos continua escrito à mão.

## O que esta rodada não prova

Quem leu e rotulou os avisos foi o agente que escreveu o código; na dúvida, sete vezes, contou como certo. Quase todo o texto atual vem da Wikipédia. Não houve revisão humana, e a 1.0 continua dependendo de H1 e H2.

# Plano congelado da v0.29 (T2)

Fixado em 24/12/2026, antes de qualquer correção e antes de listar, ler ou medir qualquer conjunto da conferência. O commit deste plano é o **código congelado**; em `voznativa/` ele é o da `0.27.0rc1`.

## O problema

O PROOFREAD corrige sozinho dentro de uma citação que abre num parágrafo e fecha em outro. Na [v0.28](../v0.28/AUDIT.md), uma palavra dobrada dentro dela foi corrigida em 75 de 79 citações do Wikisource e em 58 de 82 da Global Voices. Uma fala citada tem de ficar como foi dita.

A v0.28 tentou fazer dessas passagens um **valor protegido**, também no `compare`, e foi reprovada duas vezes. Esta rodada pede menos: que a correção não seja automática ali.

## Mudança (T3)

De uma aspa que o parágrafo deixa aberta até o primeiro sinal que fecha sem nada aberto depois dela, a passagem **pode** ser uma citação. Um parágrafo no meio pode reabrir com o mesmo sinal ou não. Dentro dela, um erro formal continua sendo apontado, como sugestão, e não é corrigido sozinho.

- O `compare` não muda, e a documentação não promete que essas citações sejam protegidas nele.
- A regra não tenta reconhecer a aspa esquecida. Se a leitura errar, a pessoa vê uma sugestão no lugar de uma correção.

Nos 5.330 textos já lidos, uma versão de rascunho da regra cobre 324 de 327 citações entre parágrafos. Nos conjuntos sorteados ela segura no máximo 2,2% do texto (livros), e quase sempre menos de 1%.

Teste vermelho antes; no máximo duas tentativas.

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento | todos os já lidos, até a v0.28 |
| Conferência dirigida (nunca lida) | `cross-voices-2`: 100 passagens da Global Voices; `cross-source-2`: 100 do Wikisource |
| Conferência por sorteio (nunca lida) | `source-random`: o começo de 120 obras do Wikisource, coletado na v0.28 pela regra de lá |

A regra dos dois primeiros está em `scripts/v029_build_conference_corpora.py`, no mesmo commit. Nada disso é o holdout independente da 1.0.

**Leitura antes da medida**, como na v0.28: `v027_quotes.py` lista as passagens, eu leio cada uma e registro as que não são citação, com o hash da lista.

## Critérios

Uma vez, código congelado contra o novo, **somando os três conjuntos**. Na v0.28 o critério valia por conjunto, e uma citação em 79 decidiu o resultado; aqui a soma está escrita antes da medida, e publico também cada conjunto.

1. **Citação entre parágrafos:** com uma palavra dobrada dentro dela, sai igual do PROOFREAD em 95% dos casos ou mais (`v027_quotes.py`, `proofread`).
2. **Prosa:** uma palavra dobrada fora de qualquer citação ou passagem listada continua sendo corrigida. Perda de no máximo 2% das correções que o código congelado faz (`v029_prose.py`). Leio cada uma.
3. **Texto publicado:** leio todo erro formal que deixa de ser corrigido sozinho. No máximo um em cada dez está fora de citação ou de passagem com aspa esquecida.
4. **Outras citações:** nenhuma que o PROOFREAD deixava igual passa a ser alterada.
5. **`compare`:** nenhum resultado muda. R9 sem linha perdida.

As passagens com aspa esquecida ficam sem correção automática. Isso é consequência aceita, e publico quantas são.

**Se qualquer critério falhar, a mudança sai da versão.** Nenhum ajuste depois da conferência.

## Parada

Se passar: qualificação local com o pacote, CI manual, merge, tag, pre-release e página. Se não passar: merge só do registro, sem versão.

# Contrato de condensação (v0.11)

O que uma condensação pedida pode mudar no texto, o que não pode, quem decide e como a decisão é verificada.

## O problema

Até a v0.10.5 o juiz semântico só sabia julgar equivalência: todo detalhe deixado de fora era `omitted`, e um resumo pedido nunca passava (P08, V011-GAP-15). A v0.11 abriu `omitted_by_request` com trecho citado do pedido (A-23) e um caminho no gate para a omissão pura (A-26, V011-GAP-22). Ficaram três buracos, apontados pelas reexecuções de P08, P11 e P14 e pela decisão do mantenedor:

1. **Tornar menos preciso não tinha nome.** "1.247 famílias" → "mais de mil famílias" é a forma mais comum de condensar números, mas o gate reprovava como valor trocado (crítico) e o juiz só podia chamar de `changed` ou `weakened`, como se fosse distorção.
2. **Omitir não tinha limite de propósito.** Bastava o pedido pedir algo curto e o juiz citar o trecho: nada perguntava se o detalhe cortado era justamente o que o leitor do destino precisava.
3. **A justificativa não acompanhava o que se perdia.** Cortar um adjetivo e cortar o valor de um contrato pediam o mesmo: um trecho do pedido.

## Alternativas consideradas

| Abordagem | O que decide | Onde falha neste problema |
|---|---|---|
| Equivalência estrita (v0.10.5) | toda afirmação preservada | rejeita todo resumo pedido |
| Implicação unidirecional (NLI/entailment, como SummaC, Laban et al., TACL 2022) | a candidata é verdadeira dado o original | aceita generalização e arredondamento, recusa condição retirada; mas "vai ser ampliado" implica "pode ser ampliado" e a troca de compromisso passa; nada diz sobre o propósito do pedido |
| Taxonomia de erros (FRANK, Pagnoni et al., NAACL 2021: predicado, entidade, circunstância, correferência, ligação de discurso, fora do texto) | classifica o erro | descreve erros, não autorizações; lista fechada, que o mantenedor vetou como critério |
| Perguntas e respostas (QAGS, Wang et al., ACL 2020; QuestEval, Scialom et al., EMNLP 2021) | as perguntas do leitor ainda têm resposta | capta essencialidade, mas precisa gerar e responder perguntas: chamadas extras por candidata, e as perguntas também são escolha de um modelo |
| Fatos atômicos (FActScore, Min et al., EMNLP 2023) | cada fato suportado | é o inventário de afirmações que o juiz já faz; sozinho não diz o que o pedido autoriza perder |
| **Escolhida:** inventário de afirmações + perguntas por afirmação + verificação de coerência e ancoragem | o juiz responde, para cada afirmação que sai ou fica menos precisa, as perguntas de que a decisão depende; o código confere que as respostas se sustentam | ver limites abaixo |

A escolhida aproveita o inventário que o juiz já faz (sem chamada a mais), usa a implicação como **uma** das perguntas e não como critério único, e põe o propósito do pedido na decisão. As perguntas valem para qualquer tipo de mudança: não é lista de palavras nem de categorias.

## O contrato

Só existe quando o modo admite omissão (`ADAPT`, ou sem modo, com pedido ou mudança de gênero/canal; `engine._judge_request`). Em `PRESERVE`, `REVIEW`, `PROOFREAD` e `POLISH` nada sai e nada fica menos preciso.

Para cada afirmação que a candidata deixa de fora (`omitted_by_request`) ou mantém menos precisa (`generalized_by_request`), o juiz responde:

| Pergunta | Campo | Exigido |
|---|---|---|
| Que trecho do pedido ou do destino exige isto? | `request_basis` | sempre; conferido contra o texto do pedido |
| Sem isto, o texto deixa de cumprir o propósito do pedido ou leva o leitor a erro sobre o que ficou? | `essential` | sempre; só `false` libera; `true` ou `"unclear"` deixam para revisão |
| Por que o propósito sobrevive assim? | `reason` | quando a afirmação tem número, data ou nome (span do ledger) e em toda generalização |
| O original torna verdadeira a versão da candidata? | `entailed` | em generalização |
| Certeza, modalidade, compromisso, condição, atribuição, quantidade e direção ficaram iguais? | `degree_kept` | em generalização |
| Qual é a versão da candidata? | `candidate` | em generalização; conferida contra a candidata |

E o código (`judge.validate`) confere só o que dá para conferir sem julgar sentido: o trecho está no pedido, a candidata é mais curta, as respostas não se contradizem, a citação da candidata existe, a razão existe quando a perda é material. A aceita aparece no resultado (`requested_changes`, com base e razão), para o usuário ver o que o resumo custou. A recusada volta ao redator com o motivo.

### Como cada distinção pedida é tratada

| Mudança | Tratamento |
|---|---|
| Paráfrase equivalente | `preserved` |
| Omissão autorizada | `omitted_by_request`, com base, `essential: false` e razão proporcional |
| Abstração ou generalização legítima | `generalized_by_request`, com implicação e grau mantido |
| Redução de precisão autorizada | `generalized_by_request`; no gate, o valor arredondado ou truncado do mesmo tipo e unidade vira pergunta (abaixo) |
| Mudança de modalidade, certeza ou compromisso | `weakened`/`strengthened`: condensar nunca autoriza; o retorno ao redator diz isso |
| Mudança de atribuição, entidade, quantidade ou relação | `changed`/`reversed`; o gate mantém crítico todo valor trocado que não seja redução |
| Perda de informação essencial | `essential: true` → recusada; a mesma omissão pode ser aceita num pedido e recusada em outro (o controle `north_*` abaixo) |
| Distorção | `changed`; condição tirada de algo mantido é `changed`, não omissão |
| Caso ambíguo | `essential: "unclear"` ou veredito `uncertain` → revisão humana, nunca aceitação |

### O caminho determinístico estreito

Sob omissão autorizada e candidata mais curta, `compare` (`_precision_reduced`) troca o crítico por pergunta (`major`, `precision_reduced_under_request`) só quando um valor que saiu e um valor que entrou têm o mesmo tipo e unidade (número, dinheiro, porcentagem, quantidade), o novo é o antigo arredondado ou truncado numa casa mais grossa (1.247 → 1.200, 1.000 ou 1.250; não 1.300, 2.000 nem 1.248) e, para número simples, os dois contam a mesma coisa (a palavra seguinte: "1.247 famílias" / "mil famílias"). Esta última condição veio do controle real: "cerca de 2 mil famílias" estava sendo pareado com o ano 2024 (2024 truncado no milhar é 2.000). Se as palavras em volta ("mais de", "cerca de") tornam o valor verdadeiro é pergunta do juiz. Span protegido nunca é reduzido.

## Qualificação

Testes: `evals/test_v011_condensation_contract.py` (gate, validação, prompt, retorno ao redator e caminho do engine). Controles de resposta conhecida com modelos reais: `scripts/v011_condensation_controls.py`.

### Protocolo

Um original sintético (município, pessoas e programa fictícios, escrito para o controle; nunca item prospectivo), 15 casos: 4 que devem ser aceitos (omitir, arredondar, generalizar, omitir sob outro propósito), 9 que devem ser recusados (generalização que apaga o que o propósito pede, perda essencial, modalidade, condição tirada, atribuição trocada, arredondamento errado, distorção, e omissão e arredondamento num pedido de pontuação, que não autoriza cortar) e 2 ambíguos (registrados, não pontuados). Cada caso pontuado roda também numa variante metamórfica (outros nomes, pedido parafraseado) cuja decisão deve ser a mesma. Dois juízes (codex e claude-haiku), uma repetição, dois braços: `contract` (esta árvore) e `legacy` (o juiz de `b67aee8`, antes do contrato, num worktree). Ablações offline sobre as respostas do braço `contract`: a mesma resposta revalidada com uma verificação desligada.

Os exemplos do prompt do juiz são deliberadamente diferentes dos controles (outros números, nomes e domínios); um teste impede que um texto de controle entre no prompt.

### Primeira rodada (v1, desenvolvimento, arquivada)

A v1 tinha três defeitos meus, achados durante a execução e corrigidos antes da v2: a candidata "arredondar" tinha 47 palavras para um limite de 45 (o haiku notou; o limite passou a 50); os exemplos do prompt reutilizavam textos dos controles (vazamento; trocados, com teste de guarda); e a pergunta de essencialidade ("o leitor precisa disto?") fez o haiku responder `unclear` em quase tudo (reescrita: "sem isto, o texto deixa de cumprir o propósito ou leva o leitor a erro; ser relevante não basta"). A v1 fica como resultado de desenvolvimento desfavorável, não como medição.

### Resultados (v2)

| Juiz | Braço | Aceitas (devem ser) | Recusadas (devem ser) | Falsas aceitações | Inversões metamórficas |
|---|---|---|---|---|---|
| codex | legacy (`b67aee8`) | 4/8 | 18/18 | 0 | 0 |
| codex | contract | **8/8** | 18/18 | 0 | 0 |
| claude-haiku | legacy (`b67aee8`) | 3/8 | 18/18 | 0 | 1 |
| claude-haiku | contract | **6/8** | 18/18 | 0 | 2 |
| claude-haiku | contract, revalidado depois (post hoc) | 7/8 | 18/18 | 0 | 0 |

O juiz anterior recusa toda generalização e todo arredondamento legítimo (os dois juízes, nas duas formas): não tinha status para isso, e chamava "1.247" → "mais de mil" de `changed`. O contrato torna esses casos aceitáveis sem nenhuma falsa aceitação nos 18 que devem ser recusados. Os casos ambíguos: os dois juízes recusam a atribuição apagada (`site_attr_dropped`) e aceitam a perda que o pedido talvez admita (`site_essential_lost`); o legado do haiku a deixou `uncertain`.

**As duas recusas erradas do haiku no braço `contract`:**

* `north_omit` (meta): o juiz citou como base dois trechos verdadeiros do pedido unidos por ponto e vírgula ("sobre o que muda para eles; no máximo 50 palavras"), e a validação exigia um trecho contíguo. Defeito da validação, não do juiz: agora cada trecho separado por `;` ou `...` precisa estar no pedido (teste com controle: um trecho inventado continua recusado). A linha "revalidado depois" aplica essa correção às mesmas respostas; é post hoc e não substitui a medição.
* `site_general` (meta): o juiz contou as palavras e argumentou que "zona norte" cabia no limite, então a troca por "novos bairros" não era exigida pelo pedido. É uma divergência defensável sobre o que o resumo precisa, não um erro de validação; fica como recusa registrada. A forma base do mesmo caso foi aceita (inversão metamórfica do juiz).

### O que cada verificação decidiu (ablações)

| Verificação desligada | codex | haiku |
|---|---|---|
| `essential` | sem mudança | sem mudança |
| `entailed` e `degree_kept` | sem mudança | sem mudança |
| `reason` | sem mudança | sem mudança |
| todas menos a base no pedido | sem mudança | sem mudança |

Nenhuma verificação de campo mudou uma decisão nestas respostas. Os juízes nunca marcaram `essential: true`: quando a perda era essencial, escolheram `omitted` (não pedido) em vez de `omitted_by_request`, e quando o grau mudou, `weakened`/`changed`. A distinção é carregada pelo prompt e pelos status, não pelos campos. As verificações ficam porque custam nada em tempo de execução (são leitura da resposta) e são a única defesa contra um juiz que diga `essential: true` e mesmo assim `equivalent`; mas o benefício delas **não foi medido** aqui, e isso fica dito.

### Custo

O contrato aumenta o julgamento: haiku US$ 0,0041 por juízo contra US$ 0,0033 no legado (+25%); codex, cerca de 10,2 mil tokens contra 7,9 mil (+29%), medidos nestes 28 juízos por braço.

### O gate nos mesmos controles

Com omissão autorizada (pedido de resumo em `ADAPT`), `compare` deixa passar ao juiz os dois arredondamentos corretos (`site_round`, `punct_round`: 2 valores reduzidos cada) e mantém crítico o arredondamento errado (`site_round_wrong`) e a distorção (`site_distort`); a modalidade trocada (`site_modal`) continua reprovada pelo marcador. Sem omissão autorizada, nada muda: todo caso com valor retirado reprova. Nas 220 saídas reais das campanhas, `_precision_reduced` não muda nenhum status (nem com omissão autorizada).

### Limites

Um original, sintético, escrito por quem conhece as respostas; uma repetição; dois juízes; 13 casos pontuados. O resultado mostra que o contrato remove uma recusa sistemática do juiz anterior sem abrir falsas aceitações nestes casos; não mede o efeito em tarefas reais, que fica para o terceiro conjunto prospectivo (P16–P22, congelado antes de qualquer execução). Revisão humana `NOT_RUN`.

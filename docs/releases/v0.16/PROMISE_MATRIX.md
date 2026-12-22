# Matriz de promessas — o que a v0.16 mudou

A matriz completa continua em [`../v0.14/PROMISE_MATRIX.md`](../v0.14/PROMISE_MATRIX.md), com o delta da [v0.15](../v0.15/PROMISE_MATRIX.md). Toda linha que não aparece aqui mantém o estado de lá. Nenhuma linha foi apagada.

## Gates da 1.0

| Gate | v0.15 | v0.16 | Evidência | O que falta |
|---|---|---|---|---|
| 1 fidelidade | PARTIAL | PARTIAL | campanha offline sem linha perdida em oito corpora, dois deles nunca lidos ([AUDIT](AUDIT.md#g6--conferência-única-código-congelado-bbf12ba-contra-o-novo-0d570dd)) | revisão humana cega; holdout independente |
| 4 falsos positivos | PARTIAL | PARTIAL | conferência única num terceiro conjunto: o diagnóstico perde 1 falso alarme e nenhum deslize real; o planner propõe menos edições ruins (36,2% → 33,7%) | holdout independente; padrões novos registrados (sigla com caixa mista, inglês sem k/w/y, clítico + verbo) |
| 6 regressões bloqueiam | PASS (CI #139) | PASS na CI final da v0.16 | a suíte barrou a primeira versão da regra de fórmula do G5 ("release 2.4") | — |

## Fila e itens herdados

| ID | Promessa | v0.15 | v0.16 | Implementação / evidência / commit |
|---|---|---|---|---|
| L05, L06, L09 | ortografia, gramática, diagnóstico | PARTIAL | PARTIAL | G3 (`5ce89e0`): falsos alarmes por classe de palavra e grafia; plural em -ia acentuado; conferido no terceiro conjunto |
| L10, L11 | NO_CHANGE, orçamento de correções | MEASURED_SMALL | MEASURED_SMALL | G4 e G5 (`a8555a7`, `762a580`): edições ruins não pedidas 38% → 32% no desenvolvimento e 36,2% → 33,7% na conferência |
| L04 | TaskContext aberto (gênero inferido) | PARTIAL | PARTIAL | citação acadêmica com espaços, vários autores ou narrativa passa a ser lida; `academic` 36 → 53 de 120 na conferência, nenhum novo nas notícias |
| I-07 | corpus real ampliado | PARTIAL | PARTIAL | terceiro conjunto por regra mecânica, manifestos em `evals/v016/` |
| I-14 | estável 1.0 | BLOCKED | BLOCKED | faltam revisão humana cega e holdout independente, que dependem de pessoas |

## Pendências da v0.15 resolvidas ou medidas

| Pendência | v0.16 |
|---|---|
| expressão inglesa depois de artigo, símbolo químico, plural latino, adjetivo posposto | corrigidos (G3), conferidos uma vez; inglês sem k/w/y ("serial killers") continua |
| plural nas notícias novas (feminino em -a depois de "as") | 29 → 32/40 no desenvolvimento; a forma em -ia acentuada agora é nome |
| cadeia nominal, tríade e tom promocional em texto científico | parte resolvida pelo gênero (G4); a cadeia nominal continua errando em textos sem citação reconhecível |
| sigla em maiúsculas lida como chat ("TB") | corrigido (G5) |

## Novas pendências registradas

| Pendência | Origem | Condição para mexer |
|---|---|---|
| sigla com caixa mista depois de artigo ("as eSF") | G6 | um conjunto novo em que conferir |
| inglês sem k, w ou y depois de artigo ("dos serial killers") | G6 | idem, sem lista de palavras inglesas |
| clítico + verbo em -a, -e ou -ía ("os explora", "os instruía") | v0.15 F1 e G6 | um léxico verbal; sem ele seria uma lista de verbos |
| cadeia nominal em texto científico sem citação reconhecível | G6 | decidir se o planner deve abster-se em `unknown` longo |

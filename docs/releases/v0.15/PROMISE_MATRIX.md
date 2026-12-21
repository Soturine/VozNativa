# Matriz de promessas — o que a v0.15 mudou

A matriz completa continua em [`../v0.14/PROMISE_MATRIX.md`](../v0.14/PROMISE_MATRIX.md). Toda linha que não aparece aqui mantém o estado de lá. Esta tabela lista só o que a v0.15 tocou, com a evidência e o commit. Nenhuma linha foi apagada.

## Gates da 1.0

| Gate | v0.14 | v0.15 | Evidência | O que falta |
|---|---|---|---|---|
| 1 fidelidade | PARTIAL | PARTIAL | campanha offline em dois corpora nunca vistos: 566/566 e 625/626, com a falta real corrigida (`e207048`) | revisão humana cega; holdout independente |
| 3 regionalidade | PARTIAL | PARTIAL | segundo referente, as cinco regiões e as 25 capitais do ALiB; capital como nível próprio (`fbc0822`) | revisão por falantes; interior dos estados; mais referentes |
| 4 falsos positivos | PARTIAL | PARTIAL | holdout fresco: nenhum falso alarme do `compare` em 240 textos novos; falso `fail` de cautela reescrita 15/18 → 0/18 na conferência (`5bd7601`) | holdout independente; falsos alarmes novos do diagnóstico (AUDIT F1) |
| 5 proveniência | BLOCKED (Q05) | ACCEPTED_RISK | opção 1, decisão do mantenedor em 21/12/2026 (`7ce13b9`) | a primeira estável limpa vira Latest |
| 6 regressões bloqueiam | PASS (CI #138) | PASS na CI final da v0.15 | a suíte completa barrou a primeira versão da regra do F2 ("preciso" → "quero") antes do commit | — |

## Fila e itens herdados

| ID | Promessa | v0.14 | v0.15 | Implementação / evidência / commit |
|---|---|---|---|---|
| A7 | diagnóstico: conjunto de conferência novo congelado; cautela reescrita legítima; 37/120 planos científicos | DEFERRED (v0.15) | DONE (medido); limites registrados | F1, F2 e F3 no [AUDIT](AUDIT.md); plano `8c673a3`; regra do F2 `5bd7601` |
| L05, L06, L09 | ortografia, gramática, diagnóstico | PARTIAL | PARTIAL | F1 em texto novo: confirmado em crase, "seje", repetição e "haver"; plural abaixo do intervalo nas notícias novas |
| L07, L21 | semântica, proteção científica | PARTIAL | PARTIAL | cautela reescrita legítima vira pergunta; retirada continua reprovando (F2) |
| L10, L11 | NO_CHANGE, orçamento de correções | MEASURED_SMALL | MEASURED_SMALL | F3: 38% das edições não pedidas em discussões científicas são ruins; motivos que mais erram listados |
| L12–L15 | atlas, dialeto, história, oralidade | TESTED_LOCAL | TESTED_LOCAL (dois referentes, cinco regiões) | F5 |
| L22 | citações, fórmulas, estrutura | PASS | PASS | número com letras coladas ("2D") vira span (`e207048`) |
| I-06 | templates e texto científico; hedge | PARTIAL | PARTIAL | hedge reescrito legítimo resolvido (F2); normas ABNT ainda dependem de uma pessoa num navegador |
| I-07 | corpus real ampliado | PARTIAL | PARTIAL | dois corpora novos por regra mecânica, com manifestos em `evals/v015/` |
| I-14 | estável 1.0 | BLOCKED | BLOCKED | Q05 resolvido; faltam revisão humana cega e holdout independente, que dependem de pessoas |
| E09 | governança de corpus | PARTIAL | PARTIAL | Q05 `ACCEPTED_RISK`; texto dos corpora novos fora do repositório |

## Novas pendências registradas (próxima rodada)

| Pendência | Origem | Condição para mexer |
|---|---|---|
| falsos alarmes do diagnóstico: expressão inglesa depois de artigo, símbolo químico lido como repetição, plural latino, adjetivo posposto | F1, discussões de 2023 e notícias novas | um terceiro conjunto em que conferir a correção, sem lista nova |
| plural nas notícias novas abaixo do intervalo (feminino em -a depois de "as") | F1 | idem |
| cadeia nominal, tríade e tom promocional em texto científico sem pedido | F3 | a regra de ação do plano: concentração confirmada num segundo conjunto |
| sigla em maiúsculas lida como abreviação de chat ("TB") | F3 | medida própria antes de qualquer mudança |

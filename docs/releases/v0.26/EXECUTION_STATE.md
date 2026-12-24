# v0.26: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v026-long-quotes`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.25](../v0.25/EXECUTION_STATE.md#encerramento-24122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, no máximo duas tentativas por hipótese. Aberta a pedido do mantenedor em 24/12/2026 ("pode abrir a v0.26 começando pelas citações longas no compare") |
| Base | `main` `e59636e` (tag `v0.25.0rc1` em `781d849`; depois dela, só o registro do encerramento) |
| Branch | `evolution/v026-long-quotes` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; apagar a branch e as worktrees desta rodada |
| Depende de confirmação | tag `v0.26.0rc1` e pre-release |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Critério de entrada

O da v0.22: três ou mais falsos alarmes, correção automática que estraga texto certo ou furo de fidelidade.

| Padrão | Decisão |
|---|---|
| mudar uma citação de mais de 300 caracteres passa sem nenhum alerta | entra (T3): furo de fidelidade |
| a mesma frase citada duas vezes com grafia diferente gera `quote_form_changed` grave em qualquer edição fora dela | entra (T3): mesma função, e reconhecer mais citações o tornaria mais comum |
| trecho estrangeiro no meio de uma frase em português, sem aspas | não entra: nenhum dano em texto publicado |

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | décimo terceiro conjunto, por regra antes de qualquer texto, com um estrato de notícias com citação longa | READY | `scripts/v026_build_conference_corpora.py` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3 | P0 | citação de qualquer tamanho como valor protegido no `compare` | READY | — |
| T4 | P0 | conferência: código congelado contra o novo, uma vez | READY | — |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| E1 | P0 | qualificação final, CI manual e merge | READY | — |

## Log

- 24/12/2026: T0. Rodada aberta a partir de `main` `e59636e`, a pedido do mantenedor.
- 24/12/2026: T3. Primeira tentativa em `29ac552`, com teste vermelho antes. Em 12 dos 37 conjuntos já lidos, toda mudança em citação longa é apontada, nenhuma curta deixa de ser e os controles não geram alerta de citação.
- 24/12/2026: o controle que apaga uma palavra fora da citação costumava pegar o mês de uma data, e a notícia já reprovava por isso, o que escondia alarmes novos. Corrigido no instrumento antes de qualquer leitura do conjunto novo; o controle é refeito nos 37 conjuntos. O instrumento passa a medir as duas versões a partir de um arquivo só (`--code`).
- 24/12/2026: T3. Desenvolvimento completo, nos 37 conjuntos já lidos: toda mudança em citação longa é apontada (274 de 274 por tipo; vírgula, 266 de 266; número, 99 de 99), nenhuma curta deixa de ser e nenhum controle gera alerta de citação em 1.750 textos. No controle de fora da citação só um resultado muda: some o alerta falso da frase citada com duas grafias. R9 sem linha perdida (19.640 comparadas); medidas da v0.25 idênticas em dez conjuntos. A primeira tentativa basta e segue para a conferência.
- 24/12/2026: T1. `news-fourteenth` (120 notícias, 31.384 palavras) e `science-2025d` (120 artigos, 74.713 palavras) conferidos contra o manifesto, sem texto nem página de conjunto anterior. `long-quotes` ainda em coleta. O disco da máquina ficou sem espaço durante a coleta; nenhum arquivo dos dois conjuntos foi truncado.
- 24/12/2026: T4. Conferência única em dois dos três conjuntos, código congelado `e950eda` contra `29ac552`. `news-fourteenth`: 22 de 22 mudanças apontadas por tipo em citação longa (número, 13 de 13), contra no máximo 1 antes. `science-2025d`: um só artigo com citação longa, apontada em todos os tipos. Nos dois, nenhuma curta perdida, nenhum alerta de citação nos controles, nenhum resultado mudado fora da citação, R9 sem linha perdida (565 e 657) e medidas da v0.25 idênticas. Falta `long-quotes`, ainda em coleta.

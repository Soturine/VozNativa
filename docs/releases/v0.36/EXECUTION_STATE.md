# v0.36: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v036-para-mim`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.35](../v0.35/EXECUTION_STATE.md#encerramento-25122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, no máximo duas tentativas. Aberta em 25/12/2026 a pedido do mantenedor: "pode abrir a v0.36 começando com esse aviso do de para mim" |
| Base | `main` `d6bb536`; em `voznativa/`, o código da `0.35.0rc1` |
| Branch | `evolution/v036-para-mim` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; tag `v0.36.0rc1` e pre-release; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | releitura dos 192 avisos da v0.34, instrumento e fontes por regra | DONE | `scripts/experiments/v036_para_mim.py` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3 | P0 | "para mim" só apontado diante de verbo, fora de começo de oração e sem avaliação antes | DONE; entra com o código da segunda tentativa, `a0714d5` | `evals/test_v036_para_mim.py` |
| T4 | P0 | leitura e conferência: código congelado contra o novo, uma vez | DONE (reprovada no critério 1) | `evals/v036/LABELS.json`; [PLAN_2.md](PLAN_2.md) |
| T5 | P0 | segunda e última tentativa, com fontes que ninguém abriu | DONE (todos os critérios cumpridos) | `evals/v036/LABELS_2.json`; [AUDIT.md](AUDIT.md) |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; a conferência não o substitui |
| E1 | P0 | qualificação final, CI manual, merge e, se passar, tag e pre-release | DONE | ver "Encerramento" |

## Encerramento (25/12/2026)

Trabalho encerrado, integrado e publicado como **`0.36.0rc1`**.

| Item | Estado |
|---|---|
| Merge | PR #41 → `main` `d7ca739`; a diferença para a cabeça conferida pela CI manual #162 (8/8, `b043f02`) está só em caminhos de evidência |
| Tag e release | `v0.36.0rc1` em `d7ca739`, pre-release; a Latest continua `v0.10.0` |
| Página | publicada sozinha pelo merge e conferida: mostra `0.36.0rc1`, com os mesmos dados da `main` |
| Branches e PRs | branch da rodada apagada (remota e local); as três worktrees removidas; nenhum PR da rodada aberto |
| Conjuntos | as duas conferências passam a ser desenvolvimento para o aviso de "para mim" |

A v0.37 não foi aberta. As pendências que separam a candidata da 1.0 dependem de pessoas.

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2). O pacote está pronto em [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md).
2. **"Para mim" em começo de oração** ("para mim fazer isso, preciso de ajuda"): o deslize não é mais apontado, porque tem a forma da opinião. Só sugeria; não mudava texto.
3. **As demais** do "Encerramento" da [v0.35](../v0.35/EXECUTION_STATE.md#encerramento-25122026), menos o aviso de "para mim", resolvido aqui.

## Log

- 25/12/2026: T0. Rodada aberta a partir de `main` `d6bb536`.
- 25/12/2026: os dumps antigos com páginas de discussão estão sendo aposentados pela Wikimedia (somem do dia 7 ao fim do mês e acabam em janeiro de 2027). A fonte de conversa vem do substituto oficial, os MediaWiki Content File Exports.
- 25/12/2026: T3 congelada antes de abrir as fontes. No desenvolvimento: 160 de 162 falsos somem, 19 de 30 certos continuam. Os testes novos falhavam no código congelado.
- 25/12/2026: T4 reprovada. Rótulos registrados em `2fa63b4`, antes da contagem. Artigos: 20 de 22 falsos somem (90,9%; mínimo 95%). Conversa: 112 de 122 (91,8%). Certos que continuam: 60 de 78. Mantidos lidos e certos: 52 de 62. Critérios 5 e 6 sem diferença.
- 25/12/2026: T5 congelada antes de abrir as fontes novas; critérios iguais.
- 25/12/2026: T5 cumprida. Rótulos registrados em `7c6e9cc`, antes da contagem. Falsos que somem: artigos 79 de 81, conversa 94 de 95. Certos que continuam: 52 de 66. Mantidos lidos e certos: 52 de 55. Critérios 5 e 6 sem diferença.
- 25/12/2026: CI manual #162 em `b043f02`, 8/8. Suíte local: 2.068 passam, 3 pulados.
- 25/12/2026: merge `d7ca739` (PR #41), tag `v0.36.0rc1` e pre-release; a página se publicou sozinha; branch e worktrees removidas.

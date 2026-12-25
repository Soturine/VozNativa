# v0.37: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v037-tense-switch`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.36](../v0.36/EXECUTION_STATE.md#encerramento-25122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, no máximo duas tentativas. Aberta em 25/12/2026 a pedido do mantenedor: "pode abrir" |
| Base | `main` `5f52332`; em `voznativa/`, o código da `0.36.0rc1` |
| Branch | `evolution/v037-tense-switch` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; tag `v0.37.0rc1` e pre-release; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | varredura do diagnóstico em texto atual, para escolher o alvo; instrumento | DONE | [PLAN.md](PLAN.md); `scripts/experiments/v037_tense_switch.py` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3 | P0 | mudança de tempo verbal só com verbo de acontecimento e marca de cena passada | DONE; entra com o código da segunda tentativa, `ffa4950` | `evals/test_v037_tense_switch.py` |
| T4 | P0 | leitura e conferência: código congelado contra o novo, uma vez | DONE (**reprovou** no critério 3) | [PLAN_3.md](PLAN_3.md); `evals/v037/LABELS.json` |
| T5 | P0 | segunda e última tentativa: regra nova, páginas que ninguém abriu | DONE (todos os critérios cumpridos) | `evals/v037/LABELS_2.json`; [AUDIT.md](AUDIT.md) |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; a conferência não o substitui |
| E1 | P0 | qualificação final, CI manual, merge e, se passar, tag e pre-release | DONE | ver "Encerramento" |

## Encerramento (25/12/2026)

Trabalho encerrado, integrado e publicado como **`0.37.0rc1`**.

| Item | Estado |
|---|---|
| Merge | PR #42 → `main` `4c2d2dd`; a diferença para a cabeça conferida pela CI manual #163 (8/8, `204f827`) está só em caminhos de evidência |
| Tag e release | `v0.37.0rc1` em `4c2d2dd`, pre-release; a Latest continua `v0.10.0` |
| Página | publicada sozinha pelo merge e conferida: mostra `0.37.0rc1`, com os mesmos dados da `main` |
| Branches e PRs | branch da rodada apagada (remota e local); as três worktrees removidas; nenhum PR da rodada aberto |
| Conjuntos | as duas conferências passam a ser desenvolvimento para o aviso de mudança de tempo verbal |

A v0.38 não foi aberta. As pendências que separam a candidata da 1.0 dependem de pessoas.

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2). O pacote está pronto em [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md).
2. **Instrumento da próxima conferência:** embaralhar a lista depois do sorteio. Aqui a ordem entregava, no trecho final, os avisos que a regra nova mantém.
3. **Mudança de tempo verbal que se perde:** verbos fora da lista ("deixa", "institui") e "nesse período". Só sugere; não muda texto.
4. **As demais** do "Encerramento" da [v0.36](../v0.36/EXECUTION_STATE.md#encerramento-25122026).

## Log

- 25/12/2026: T0. Rodada aberta a partir de `main` `5f52332`.
- 25/12/2026: T1. Varredura em 27.346 parágrafos: 431 avisos de mudança de tempo verbal, quase todos falsos na amostra lida; 13 correções automáticas em 36.283 parágrafos, todas certas.
- 25/12/2026: T3 congelada antes de abrir as fontes. No desenvolvimento, dos 1.780 avisos ficam 19. Suíte: 2.073 passam, 3 pulados.
- 25/12/2026: T4, primeira lista descartada sem rótulo nem contagem: a coleta tinha rodado com o código novo, e não com o congelado. Instrumento corrigido e páginas trocadas; a regra continua a de `954caa3` ([PLAN_2.md](PLAN_2.md)).
- 25/12/2026: T4. 427 avisos lidos às cegas. Os falsos somem todos (292 de 292), mas só 6 dos 13 certos continuam: o critério 3 pedia 60%. Reprovou. T5 aberta com plano próprio.
- 25/12/2026: T5, regra nova congelada antes de abrir as páginas. Suíte: 2.073 passam, 3 pulados.
- 25/12/2026: T5 cumprida. Rótulos registrados em `a83f38f`, antes da contagem. Falsos que somem: 296 de 296. Certos que continuam: 11 de 16. Mantidos lidos e certos: 51 de 60. Critérios 5 e 6 sem diferença. Ressalva: a ordem da lista entregava os mantidos no trecho final; a próxima conferência tem de embaralhar a lista depois do sorteio.
- 25/12/2026: CI manual #163 em `204f827`, 8/8. Suíte local: 2.073 passam, 3 pulados. Qualificação local: tudo passa; `review:pty` não roda neste ambiente.
- 25/12/2026: merge `4c2d2dd` (PR #42), tag `v0.37.0rc1` e pre-release; a página se publicou sozinha; branch e worktrees removidas.

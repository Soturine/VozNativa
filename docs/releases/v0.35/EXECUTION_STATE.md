# v0.35: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v035-suggest-only`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.34](../v0.34/EXECUTION_STATE.md#encerramento-25122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, uma conferência. Aberta em 25/12/2026: à recomendação das duas mudanças, o mantenedor respondeu "continue e pode abrir a v0.34 depois"; com a v0.34 já encerrada, lido como o sim para a v0.35 |
| Base | `main` `2927dfa`; em `voznativa/`, o código da `0.33.0rc1` |
| Branch | `evolution/v035-suggest-only` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; tag `v0.35.0rc1` e pre-release; publicar a página; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | instrumento da conferência e fontes por regra | DONE | `scripts/experiments/v035_suggest_only.py` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3 | P0 | palavra repetida só sugerida; "ter" só com sinal claro | DONE (aguarda a conferência) | `evals/test_v035_suggest_only.py` |
| T4 | P0 | conferência: código congelado contra o novo, uma vez | READY | — |
| S1 | P1 | página publicada sozinha a cada mudança na `main`, com versão, exemplos e medidas gerados do projeto; teste que reprova documento atrasado | READY | — |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; a conferência não o substitui |
| E1 | P0 | qualificação final, CI manual, merge e, se passar, tag, pre-release e página | READY | — |

## Log

- 25/12/2026: T0. Rodada aberta a partir de `main` `2927dfa`, com as duas decisões que faltavam.
- 25/12/2026: T3 congelada antes de abrir a lista da conferência. Suíte: 2.055 passam, 3 pulados. Dezenove testes antigos exigiam a correção automática da palavra repetida e passaram a exigir a sugestão. Os que a usavam para provar a proteção das citações agora usam a crase, que o PROOFREAD ainda corrige: sem isso, passariam sem provar nada.
- 25/12/2026: pedido do mantenedor durante a rodada: a página deve se atualizar sozinha. Entra como S1, separado da T3.

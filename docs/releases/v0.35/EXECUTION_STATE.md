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
| T3 | P0 | palavra repetida só sugerida; "ter" só com sinal claro | DONE; "ter" em `50a093f`, palavra repetida em `33a3a26`, na segunda tentativa | `evals/test_v035_suggest_only.py`; [PLAN_2.md](PLAN_2.md) |
| T4 | P0 | conferência: código congelado contra o novo | DONE | primeira: "ter" passou, palavra repetida reprovou; segunda: todos os critérios cumpridos ([AUDIT](AUDIT.md)) |
| S1 | P1 | página publicada sozinha a cada mudança na `main`, com versão, exemplos e medidas gerados do projeto; teste que reprova documento atrasado | DONE | `.github/workflows/pages.yml`, `evals/test_v035_in_step.py` |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; a conferência não o substitui |
| E1 | P0 | qualificação final, CI manual, merge e, se passar, tag, pre-release e página | DONE | ver "Encerramento" |

## Encerramento (25/12/2026)

Trabalho encerrado, integrado e publicado como **`0.35.0rc1`**.

| Item | Estado |
|---|---|
| Merge | PR #40 → `main` `cc189f1`; a diferença para a cabeça conferida pela CI manual #161 (8/8, `fac44e7`) está só em caminhos de evidência |
| Tag e release | `v0.35.0rc1` em `cc189f1`, pre-release; a Latest continua `v0.10.0` |
| Página | publicada sozinha pelo merge, sem disparo manual, e conferida: mostra `0.35.0rc1`, com os mesmos dados da `main` |
| Branches e PRs | branch da rodada apagada (remota e local); as três worktrees removidas; nenhum PR aberto |
| Conjuntos | as duas conferências passam a ser desenvolvimento, inclusive a metade `conf` dos livros do Project Gutenberg |

A v0.36 não foi aberta. As pendências abaixo não estragam texto sozinhas, e as que separam a candidata da 1.0 dependem de pessoas.

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2). O pacote está pronto em [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md).
2. **Aviso de "para mim" antes de infinitivo:** 162 de 192 avisos eram falsos na [v0.34](../v0.34/AUDIT.md). Só sugere; não muda texto.
3. **As demais** do "Encerramento" da [v0.33](../v0.33/EXECUTION_STATE.md#encerramento-25122026), menos a palavra repetida, resolvida aqui.

## Log

- 25/12/2026: T0. Rodada aberta a partir de `main` `2927dfa`, com as duas decisões que faltavam.
- 25/12/2026: T3 congelada antes de abrir a lista da conferência. Suíte: 2.055 passam, 3 pulados. Os testes antigos que exigiam a correção automática da palavra repetida passaram a exigir a sugestão. Os que a usavam para provar a proteção das citações agora usam a crase, que o PROOFREAD ainda corrige: sem isso, passariam sem provar nada.
- 25/12/2026: pedido do mantenedor durante a rodada: a página deve se atualizar sozinha. Entra como S1, separado da T3.
- 25/12/2026: T4, primeira conferência: 46.435 parágrafos, 230 avisos lidos e registrados antes da contagem (`b1101fa`). "Ter": critérios 3 a 6 cumpridos (artigos 147 de 148 falsos somem; conversa 18 de 18; 30 de 38 mantidos estão certos). Palavra repetida: 11.262 correções sozinhas passam a nenhuma e nada deixa de ser apontado, mas o critério 7 **reprovou**: em 1 parágrafo a correção da crase mexeu na repetição.
- 25/12/2026: T3, segunda tentativa, congelada com o [PLAN_2.md](PLAN_2.md) antes de abrir as fontes novas.
- 25/12/2026: T4, segunda conferência, 5.099 parágrafos novos: 2.082 correções sozinhas passam a nenhuma e nada mais muda. Dez conjuntos já lidos, para as duas mudanças: nenhum tipo de erro deixa de ser apontado; R9 com 4.691 linhas, nenhuma perdida.
- 25/12/2026: CI manual #161 em `fac44e7`, 8/8. Suíte local: 2.063 passam, 3 pulados.
- 25/12/2026: merge `cc189f1` (PR #40), tag `v0.35.0rc1` e pre-release; a página se publicou sozinha; branch e worktrees removidas.

# v0.23: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v023-names-scores`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.22](../v0.22/EXECUTION_STATE.md#encerramento-23122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | o mesmo da v0.22: encerramento finito, no máximo duas tentativas por hipótese. Aberta a pedido explícito do mantenedor em 23/12/2026 ("pode abrir a v0.23 com os padrões novos") |
| Base | `main` `a30e665` (tag `v0.22.0rc1` em `ecdb9a1`; depois dela, só o registro do encerramento) |
| Branch | `evolution/v023-names-scores` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; apagar a branch e as worktrees desta rodada |
| Perguntar antes | tag e pre-release |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Critério de entrada

Vale a regra de parada da v0.22: só vira correção o padrão com três ou mais falsos alarmes, a correção automática que estraga texto certo ou o furo de fidelidade.

| Padrão registrado na v0.22 | Casos nos corpora já lidos | Decisão |
|---|---|---|
| nome científico tomado por palavra repetida | 1, com correção automática | entra (T3) |
| placar "1x0" não protegido | dezenas; furo de fidelidade | entra (T4) |
| "Deus os abençoe" tomado por erro de concordância | 3, só sugestão | entra (T5) |
| "fizeram um minuto de silêncio"; "por muitos está" | 1 cada, só sugestão | não entram; continuam registrados |

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | décimo conjunto, por regra antes de qualquer texto: notícias e ciência como antes, mais dois estratos dirigidos (futebol, e artigos com nome científico repetido), para que a conferência tenha os casos | READY | — |
| T2 | P0 | plano congelado antes da primeira medida | READY | — |
| T3 | P0 | nome científico repetido ("Coturnix coturnix"): a correção automática não pode apagar metade do nome | READY | — |
| T4 | P0 | placar, escala e medida escritos "1x0", "6x1", "10x15" | READY | — |
| T5 | P1 | clítico depois de nome divino, antes de subjuntivo de desejo ("Deus os abençoe") | READY | — |
| T6 | P0 | conferência única: código congelado contra o novo | READY | — |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| H3 | — | herdados sem mudança: B4 condensação; B9 Codex e Gemini; composto sem hífen com substantivo; P3 do planner com uma pista fraca sozinha; fontes licenciadas de conversa, comunidades digitais e regionalidade entre 1889 e 1994 | BLOCKED (medição; hosts; léxico; fonte) | herdado |
| E1 | P0 | qualificação final, CI manual e merge | READY | — |

## Log

- 23/12/2026: T0. Rodada aberta a partir de `main` `a30e665`, a pedido do mantenedor.

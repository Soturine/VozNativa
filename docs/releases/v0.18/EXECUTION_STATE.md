# Estado de execução e retomada — v0.18 (aberta em 22/12/2026)

> **Documento de retomada (HANDOFF).** Único estado durável desta rodada. Quem continuar: `git fetch origin`, `git switch evolution/v018-acronyms-adverbs-triads`, `git status` limpo, ler a "Fila" e retomar o primeiro item `READY`. Não repetir item `DONE`. A rodada parte do "Encerramento" da [v0.17](../v0.17/EXECUTION_STATE.md#encerramento-22122026). Evidência bruta fica fora do Git, conforme a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | o mesmo da v0.17: rodadas autônomas, sem parar para perguntar; valem as autorizações e proibições da v0.14; o pedido desta rodada é tratar os padrões novos que a conferência da v0.17 deixou registrados |
| Base | `main` `2939872` (tag `v0.17.0rc1` em `2e3331a`; depois só o registro do encerramento) |
| Branch | `evolution/v018-acronyms-adverbs-triads` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; candidata (tag anotada + pre-release) se houver mudança de produto qualificada; apagar branches integradas desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.15](../v0.15/EXECUTION_STATE.md#estados), incluindo `FRESH_HOLDOUT`.

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| K0 | P0 | abertura: fila, caminho de evidência da CI, branch | DONE | este documento; `docs/releases/v0.18/EXECUTION_STATE.md` em `EVIDENCE_PATHS` com teste |
| K1 | P0 | quinto conjunto de conferência (notícias depois das 480 páginas já usadas; ciência de 2020), escolhido por regra antes de qualquer correção | READY | — |
| K2 | P0 | plano congelado antes da primeira medida no conjunto novo | READY | — |
| K3 | P0 | diagnóstico: sigla toda em maiúsculas igual a um determinante ("SUAS alterou"); advérbio depois de determinante ("dos aproximadamente", "todos acima"); termo composto sem hífen ("os conta próprias") | READY | casos da conferência da v0.17 |
| K4 | P1 | planner: tríade sobre lista real em texto científico, o motivo que mais erra depois da v0.17 | READY | rótulos da v0.17 em `../v012-integral-evidence/v017-conf-f3/` |
| K5 | P0 | conferência única no conjunto novo: código congelado contra o novo | READY | depois de K3 e K4 |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o K1 não o substitui |
| H3 | — | B4 condensação; B9 Codex e Gemini; clítico + verbo fora da coordenação ("e as reúne") | BLOCKED (medição; hosts; léxico) | herdado |
| E1 | P0 | qualificação final, CI manual, merge; candidata se houver mudança de produto | READY | depois de K5 |

## Log

- 22/12/2026: K0. Rodada aberta a partir de `main` `2939872`.

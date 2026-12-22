# v0.20: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v020-participles`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.19](../v0.19/EXECUTION_STATE.md#encerramento-22122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | o mesmo da v0.19: rodadas autônomas, sem parar para perguntar; valem as autorizações e proibições da v0.14; o pedido desta rodada é tratar o padrão novo que a conferência da v0.19 registrou |
| Base | `main` `faadb8c` (tag `v0.19.0rc1` em `903e125`; depois dela, só o registro do encerramento) |
| Branch | `evolution/v020-participles` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; candidata (tag anotada + pre-release) se houver mudança de produto qualificada; apagar as branches integradas desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.15](../v0.15/EXECUTION_STATE.md#estados), incluindo `FRESH_HOLDOUT`.

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| M0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento; `docs/releases/v0.20/EXECUTION_STATE.md` em `EVIDENCE_PATHS`, com teste |
| M1 | P0 | sétimo conjunto de conferência, escolhido por regra antes de qualquer correção: notícias depois das 720 páginas já usadas e ciência de 2018 | READY | — |
| M2 | P0 | plano congelado antes da primeira medida no conjunto novo | READY | — |
| M3 | P0 | diagnóstico de concordância: pronome antes de particípio, no tempo composto ("tendo alguns assinalado") | READY | — |
| M4 | P0 | conferência única no conjunto novo: código congelado contra o novo | READY | — |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o M1 não o substitui |
| H3 | — | herdados sem mudança: B4 condensação; B9 Codex e Gemini; clítico + verbo fora da coordenação ("e as reúne"); composto sem hífen ("os conta próprias"); P3 com uma pista fraca sozinha (`sci-0048`) | BLOCKED (medição; hosts; léxico) | herdado |
| E1 | P0 | qualificação final, CI manual e merge; candidata se houver mudança de produto | READY | — |

## Log

- 22/12/2026: M0. Rodada aberta a partir de `main` `faadb8c`.

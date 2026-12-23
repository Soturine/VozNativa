# v0.22: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v022-crase-clitics`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.21](../v0.21/EXECUTION_STATE.md#encerramento-23122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | o mandato de consolidação da v0.20 (encerramento finito, uma versão por rodada, no máximo duas tentativas por hipótese), com rodadas autônomas. A rodada foi aberta a pedido explícito do mantenedor em 23/12/2026 ("pode abrir a v0.22 com os padrões novos") |
| Base | `main` `1478aff` (tag `v0.21.0rc1` em `92d2b0f`; depois dela, o registro do encerramento e o PR #24 de outra sessão, `redact` com apóstrofo) |
| Branch | `evolution/v022-crase-clitics` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; candidata (tag anotada + pre-release) se houver mudança de produto qualificada; apagar as branches integradas desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |
| Coordenação | outra sessão integra correções do `redact` na `main`; antes do merge da release, conferir `git log HEAD..origin/main` e combinar por mensagem |

## Estados

Os da [v0.15](../v0.15/EXECUTION_STATE.md#estados), incluindo `FRESH_HOLDOUT`, e os do mandato de consolidação (PASS, PARTIAL, MEASURED_SMALL, TESTED_LOCAL, BLOCKED, NOT_RUN, NOT_ADOPTED, ACCEPTED_RISK, N/A).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| P0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento; `docs/releases/v0.22/EXECUTION_STATE.md` em `EVIDENCE_PATHS`, com teste |
| P1 | P0 | nono conjunto de conferência, escolhido por regra antes de qualquer correção: notícias depois das 960 páginas já usadas e ciência de 2016 | IN_PROGRESS | regra em `33f0ef7`, commitada antes de qualquer texto; coleta em andamento |
| P2 | P0 | plano congelado antes da primeira medida no conjunto novo | DONE | [PLAN.md](PLAN.md), `da0410b` |
| P3 | P0 | crase antes de palavra em -ar que pode ser adjetivo ("à regular participação"), com correção automática que tira uma crase certa (conferência da v0.21) | DONE (desenvolvimento) | `f3477d0` |
| P4 | P0 | clítico depois de "e", antes de verbo em -a ("e os coloca", "e as transforma"; herdado "e as reúne") | DONE (desenvolvimento, segunda tentativa) | `f3477d0` |
| P5 | P0 | conferência única no conjunto novo: código congelado contra o novo | READY | — |
| S1 | P0 | fontes históricas nomeadas pelo mantenedor: página oficial, termos, licença e adequação | READY | [PLAN_CONSOLIDATION.md](PLAN_CONSOLIDATION.md) |
| A3 | P0 | atlas histórico e regional: conjunto datado de 1889, com província | READY | idem |
| A4 | P1 | vocabulário por período e sentido em `regional check` | READY | idem |
| O1 | P0 | oralidade: estrato de fala transcrita (`speech-2024` para desenvolvimento, `speech-2023` para conferência) | READY | idem |
| G1 | P1 | gêneros e subgêneros, a partir da leitura dos corpora | READY | idem |
| C1 | P1 | comunidades: termos dos packs contados em corpora datados | READY | idem |
| V1 | P2 | temas e voz autoral: estado e o que depende de pessoas | READY | idem |
| M1 | P1 | política `soturine-upstream-maintenance` presente nas ferramentas do ecossistema | READY | — |
| Q1 | P0 | integração dos PRs #20, #21, #23, #24 e #25, com CI final consolidada | READY | #25 incorporado em `9ae5c4a` |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o P1 não o substitui |
| H3 | — | herdados sem mudança: B4 condensação; B9 Codex e Gemini; composto sem hífen com substantivo ("os conta próprias"); P3 do planner com uma pista fraca sozinha (`sci-0048`); atlas histórico (A3 da v0.20) | BLOCKED (medição; hosts; léxico; fonte) | herdado |
| E1 | P0 | qualificação final, CI manual e merge; candidata se houver mudança de produto | READY | — |

## Log

- 23/12/2026: P0. Rodada aberta a partir de `main` `1478aff`, a pedido do mantenedor.
- 23/12/2026: P1 a P4. Conjunto novo por regra, plano congelado e as duas correções no desenvolvimento.
- 23/12/2026: o mantenedor ampliou a rodada (capacidades pendentes da consolidação e corpora novos). As frentes S1, A3, A4, O1, G1, C1, V1, M1 e Q1 entraram na fila, com critérios em [PLAN_CONSOLIDATION.md](PLAN_CONSOLIDATION.md), antes de baixar qualquer texto novo.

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
| P1 | P0 | nono conjunto de conferência, escolhido por regra antes de qualquer correção: notícias depois das 960 páginas já usadas e ciência de 2016 | DONE | regra em `33f0ef7`, commitada antes de qualquer texto; manifestos em `51689b6` e `032c0ed` |
| P2 | P0 | plano congelado antes da primeira medida no conjunto novo | DONE | [PLAN.md](PLAN.md), `da0410b` |
| P3 | P0 | crase antes de palavra em -ar que pode ser adjetivo ("à regular participação"), com correção automática que tira uma crase certa (conferência da v0.21) | DONE (desenvolvimento) | `f3477d0` |
| P4 | P0 | clítico depois de "e", antes de verbo em -a ("e os coloca", "e as transforma"; herdado "e as reúne") | DONE (desenvolvimento, segunda tentativa) | `f3477d0` |
| P5 | P0 | conferência única no conjunto novo: código congelado contra o novo | DONE | `da0410b` contra `1c5b552`; nenhum critério falhou; [AUDIT.md](AUDIT.md) |
| S1 | P0 | fontes históricas nomeadas pelo mantenedor: página oficial, termos, licença e adequação | DONE | `d1c93f4`; [AUDIT.md](AUDIT.md), S1 |
| A3 | P0 | atlas histórico e regional: conjunto datado de 1889, com província | DONE | `ebb4994` |
| A4 | P1 | vocabulário por período e sentido em `regional check` | DONE | `ebb4994` |
| O1 | P0 | oralidade: estrato de fala transcrita (`speech-2024` para desenvolvimento, `speech-2023` para conferência) | MEASURED_SMALL | `d1c93f4`, `728dc55`; só fala formal transcrita |
| G1 | P1 | gêneros e subgêneros, a partir da leitura dos corpora | DONE | `1c5b552`: `discurso-de-plenario` |
| C1 | P1 | comunidades: termos dos packs contados em corpora datados | NOT_ADOPTED | `1c5b552`: contagem feita; nenhum pack subiu de nível, falta corpus dessas comunidades |
| V1 | P2 | temas e voz autoral: estado e o que depende de pessoas | BLOCKED (pessoas) | sem mudança de produto; depende de H1 |
| M1 | P1 | política `soturine-upstream-maintenance` presente nas ferramentas do ecossistema | DONE | lida nos sete repositórios; sem mudança |
| Q1 | P0 | integração dos PRs #20, #21, #23, #24 e #25, com CI final consolidada | DONE | #25 incorporado em `9ae5c4a`; CI manual #147, 8/8 |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o P1 não o substitui |
| H3 | — | herdados sem mudança: B4 condensação; B9 Codex e Gemini; composto sem hífen com substantivo ("os conta próprias"); P3 do planner com uma pista fraca sozinha (`sci-0048`) | BLOCKED (medição; hosts; léxico) | herdado |
| E1 | P0 | qualificação final, CI manual e merge; candidata se houver mudança de produto | DONE | PR #26 → `main` `ecdb9a1`; CI manual #147 (8/8, `c2153b5`); tag `v0.22.0rc1` e pre-release |

## Encerramento (23/12/2026)

Trabalho encerrado e integrado. Resultado: candidata `0.22.0rc1`, não a 1.0 estável.

| Item | Estado |
|---|---|
| Merge | PR #26 → `main` `ecdb9a1`; a diferença para a cabeça conferida pela CI manual #147 (8/8, `c2153b5`) está só em caminhos de evidência |
| Tag e release | tag anotada `v0.22.0rc1` em `ecdb9a1`, a pedido do mantenedor; [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.22.0rc1); Latest continua `v0.10.0`; sem PyPI |
| PRs de outra sessão | #20 a #25 integrados e cobertos por CI completa |
| Branches e PRs | branch da rodada apagada (remota e local); as quatro worktrees da rodada removidas; nenhum PR aberto |
| Conjuntos | o nono conjunto e os dois estratos de fala passam a ser desenvolvimento; uma próxima conferência precisa de conjunto novo |
| Próxima rodada | não aberta |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas e separam a candidata da 1.0.
2. **Achados da conferência**, sem correção:
   - nome científico depois de parêntese ("(Coturnix coturnix)"), com correção automática que apagaria metade do nome. É o mais sério;
   - placar trocado ("1x0") passa sem aviso.
3. **Conferido só no desenvolvimento:** P3 e P4, porque o nono conjunto não tem os casos.
4. **Falta fonte licenciada:** conversa espontânea, comunidades digitais e regionalidade entre 1889 e 1994.
5. **Herdados sem mudança:** B4; B9; composto sem hífen com substantivo; P3 do planner com uma pista fraca sozinha.

## Log

- 23/12/2026: P0. Rodada aberta a partir de `main` `1478aff`, a pedido do mantenedor.
- 23/12/2026: P1 a P4. Conjunto novo por regra, plano congelado e as duas correções no desenvolvimento.
- 23/12/2026: o mantenedor ampliou a rodada (capacidades pendentes da consolidação e corpora novos). As frentes S1, A3, A4, O1, G1, C1, V1, M1 e Q1 entraram na fila, com critérios em [PLAN_CONSOLIDATION.md](PLAN_CONSOLIDATION.md), antes de baixar qualquer texto novo.
- 23/12/2026: S1 a C1. Fontes lidas, 109 registros de 1889, estrato de fala medido, um furo de fidelidade corrigido (hora com minutos) e um gênero novo.
- 23/12/2026: P5. Conferência única: nenhum critério falhou, e nenhuma correção veio depois. Dois achados ficam registrados: nome científico depois de parêntese e placar.
- 23/12/2026: CI manual #147 em `c2153b5`, 8/8; registrada em `evals/qualification/external.json`.
- 23/12/2026: merge `ecdb9a1` (PR #26); branch e worktrees removidas; seção "Encerramento" registrada.
- 23/12/2026: tag `v0.22.0rc1` e pre-release publicadas, com a confirmação do mantenedor.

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
| K1 | P0 | quinto conjunto de conferência (notícias depois das 480 páginas já usadas; ciência de 2020), escolhido por regra antes de qualquer correção | DONE | regra `f16b6d6`, manifestos `7e404c6`; 120 + 120 itens, sem sobreposição com conjuntos anteriores |
| K2 | P0 | plano congelado antes da primeira medida no conjunto novo | DONE | [PLAN](PLAN.md), `207e6c7` (= código congelado) |
| K3 | P0 | diagnóstico: sigla toda em maiúsculas igual a um determinante ("SUAS alterou"); advérbio depois de determinante ("dos aproximadamente", "todos acima"); termo composto sem hífen ("os conta próprias") | FRESH_HOLDOUT | `aa9555c`, `c55482e`; sigla e advérbio corrigidos; o composto sem hífen escondia erros injetados no desenvolvimento e foi revertido (limite); na conferência sai "esses acima", nenhum deslize real perdido |
| K4 | P1 | planner: tríade sobre lista real em texto científico, o motivo que mais erra depois da v0.17 | FRESH_HOLDOUT | `1fca42a`; o sufixo abstrato não conta sozinho; edições ruins não pedidas 28,7% → 22,4% na conferência, nenhuma `justified` perdida lá (uma no desenvolvimento, `sci-0048`) |
| K5 | P0 | conferência única no conjunto novo: código congelado contra o novo | DONE | os seis critérios passam; R9 565/565 e 639/639; [AUDIT](AUDIT.md#k5--conferência-única-código-congelado-207e6c7-contra-o-novo-7e404c6) |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o K1 não o substitui |
| H3 | — | B4 condensação; B9 Codex e Gemini; clítico + verbo fora da coordenação ("e as reúne") | BLOCKED (medição; hosts; léxico) | herdado |
| E1 | P0 | qualificação final, CI manual, merge; candidata se houver mudança de produto | DONE | PR #17; CI manual #142 (51063445659) em `d55e722`, 8/8; merge `473b7c1`; tag `v0.18.0rc1` e pré-lançamento |

## Encerramento (22/12/2026)

Rodada encerrada dentro do mandato autônomo. Resultado: candidata `0.18.0rc1`, não a 1.0 estável.

| Item | Estado final |
|---|---|
| Merge | PR #17 → `main` `473b7c1`; diferença para a cabeça conferida pela CI manual #142 (8/8, `d55e722`) só em caminhos de evidência (`ci_evidence`: PASS, `evidence_only`) |
| Tag e release | tag anotada `v0.18.0rc1` em `473b7c1`; [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.18.0rc1); Latest continua `v0.10.0`; sem PyPI |
| Branches e PRs | branch da rodada apagada (remota e local); só `main` no GitHub; nenhuma PR aberta; worktree congelada `../v018-frozen` removida |
| Ponto qualificado | a tag `v0.18.0rc1`; depois dela a `main` recebe só este registro |
| Conjuntos | o quinto conjunto (`news-fifth`, `science-2020`) foi lido na conferência e passa a ser desenvolvimento; uma próxima conferência precisa de um sexto conjunto (Wikinotícias depois de 600 páginas; SciELO de 2019) |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas de fora da equipe. Nenhuma rodada autônoma as resolve; são o que separa a candidata da 1.0.
2. **Padrões novos da conferência**, registrados sem correção: clítico depois de vírgula antes do subjuntivo ("as doses, as utilizem"); termo inglês sem k, w ou y nas duas palavras ("as big techs"); advérbio de tempo e pronome objeto depois de determinante ("Esses agora", "a todos trouxe"); escrita inclusiva com barra ("as/os"); repetição dentro de citação literal ("teste teste teste").
3. **A sigla em maiúsculas foi conferida só no desenvolvimento**: o quinto conjunto não tem o padrão. O advérbio foi conferido nos dois ("esses acima").
4. **Composto sem hífen** ("os conta próprias"): tentado e revertido; a grafia não dá o gênero. Continua limite.
5. **Planner**: a regra P3 não age sobre uma pista fraca sozinha, e por isso uma edição `justified` de metadiscurso vazio saiu no desenvolvimento (`sci-0048`). Mexer nela muda todas as pistas fracas.
6. **Clítico + verbo fora da coordenação** ("e as reúne"), **B4** (condensação) e **B9** (Codex e Gemini): herdados sem mudança.

## Log

- 22/12/2026: K0. Rodada aberta a partir de `main` `2939872`.
- 22/12/2026: K1–K5. Quinto conjunto por regra; plano congelado; K3 e K4 no desenvolvimento (suíte 1812, R9 idêntico nos dez corpora; a regra do composto sem hífen revertida pela medida); conferência única com os seis critérios aprovados. Evidência em `../v012-integral-evidence/v018-*`.
- 22/12/2026: E1. PR #17 aberta; CI manual #142 em `d55e722`, 8/8; registrada em `evals/qualification/external.json`.
- 22/12/2026: merge `473b7c1` (PR #17); tag `v0.18.0rc1` e pre-release; branch e worktree congelada removidas; seção "Encerramento" registrada.

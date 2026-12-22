# Estado de execução e retomada — v0.17 (aberta em 22/12/2026)

> **Documento de retomada (HANDOFF).** Único estado durável desta rodada. Quem continuar: `git fetch origin`, `git switch evolution/v017-clitics-and-compounds`, `git status` limpo, ler a "Fila" e retomar o primeiro item `READY`. Não repetir item `DONE`. A rodada parte do "Encerramento" da [v0.16](../v0.16/EXECUTION_STATE.md#encerramento-21122026). Evidência bruta fica fora do Git, conforme a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | o mesmo da v0.16: rodadas autônomas, sem parar para perguntar; valem as autorizações e proibições da v0.14; o pedido desta rodada é tratar os padrões que a v0.16 deixou registrados |
| Base | `main` `a0bad14` (tag `v0.16.0rc1` em `ca4290d`; depois só o registro do encerramento) |
| Branch | `evolution/v017-clitics-and-compounds` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; candidata (tag anotada + pre-release) se houver mudança de produto qualificada; apagar branches integradas desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.15](../v0.15/EXECUTION_STATE.md#estados), incluindo `FRESH_HOLDOUT`.

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| K0 | P0 | abertura: fila, caminho de evidência da CI, branch | DONE | este documento; `docs/releases/v0.17/EXECUTION_STATE.md` em `EVIDENCE_PATHS` com teste |
| K1 | P0 | quarto conjunto de conferência (notícias e ciência de 2021), escolhido por regra antes de qualquer correção | DONE | regra `1ce2513`, manifestos `c22c96e`; 120 + 120 itens, sem sobreposição com conjuntos anteriores |
| K2 | P0 | plano congelado antes da primeira medida no conjunto novo | DONE | [PLAN](PLAN.md), `96c14d7` (= código congelado) |
| K3 | P0 | diagnóstico: sigla com caixa mista ("as eSF"); termo inglês composto ("dos serial killers"); clítico + verbo pelo imperfeito em -ía ("os instruía") e pela coordenação ("os oprime e os explora") | FRESH_HOLDOUT | `f076467`; os sete falsos alarmes da v0.16 somem no desenvolvimento; na conferência os sinais são idênticos (o padrão não aparece lá); acerto perdido aceito: "as baía" |
| K4 | P1 | planner: cadeia nominal em texto científico longo que o roteador deixa em `unknown` | FRESH_HOLDOUT | `7e58c7b`; "N de N" sem artigo é composto, cadeia repetida é termo; edições ruins não pedidas 34,4% → 23,2% na conferência, nenhuma `justified` perdida |
| K5 | P0 | conferência única no conjunto novo: código congelado contra o novo | DONE | os seis critérios passam; R9 568/568 e 640/640; [AUDIT](AUDIT.md#k5--conferência-única-código-congelado-96c14d7-contra-o-novo-c22c96e) |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o K1 não o substitui |
| H3 | — | B4 condensação; B9 Codex e Gemini; clítico + verbo em -a/-e fora da coordenação ("ele os acompanha") | BLOCKED (medição; hosts; léxico) | herdado |
| E1 | P0 | qualificação final, CI manual, merge; candidata se houver mudança de produto | DONE | PR #16; CI manual #141 (50999437917) em `8056f47`, 8/8; merge `2e3331a`; tag `v0.17.0rc1` e pré-lançamento |

## Encerramento (22/12/2026)

Rodada encerrada dentro do mandato autônomo. Resultado: candidata `0.17.0rc1`, não a 1.0 estável.

| Item | Estado final |
|---|---|
| Merge | PR #16 → `main` `2e3331a`; diferença para a cabeça conferida pela CI manual #141 (8/8, `8056f47`) só em caminhos de evidência (`ci_evidence`: PASS, `evidence_only`) |
| Tag e release | tag anotada `v0.17.0rc1` em `2e3331a`; [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.17.0rc1); Latest continua `v0.10.0`; sem PyPI |
| Branches e PRs | branch da rodada apagada (remota e local); só `main` no GitHub; nenhuma PR aberta; worktree congelada `../v017-frozen` removida |
| Ponto qualificado | a tag `v0.17.0rc1`; depois dela a `main` recebe só este registro |
| Conjuntos | o quarto conjunto (`news-fourth`, `science-2021`) foi lido na conferência e passa a ser desenvolvimento; uma próxima conferência precisa de um quinto conjunto (Wikinotícias depois de 480 páginas; SciELO de 2020) |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas de fora da equipe. Nenhuma rodada autônoma as resolve; são o que separa a candidata da 1.0.
2. **Padrões novos da conferência**, registrados sem correção: sigla toda em maiúsculas igual a um determinante ("SUAS alterou", quatro vezes num texto); advérbio depois de determinante ("dos aproximadamente", "todos acima"); termo composto sem hífen ("os conta próprias").
3. **O K3 foi conferido só no desenvolvimento**: o quarto conjunto não tem nenhum dos quatro padrões.
4. **Planner**: o motivo que mais erra agora é a tríade sobre lista real em texto científico.
5. **Clítico + verbo fora da coordenação** ("e as reúne"), **B4** (condensação) e **B9** (Codex e Gemini): herdados sem mudança.

## Log

- 22/12/2026: K0. Rodada aberta a partir de `main` `a0bad14`.
- 22/12/2026: K1–K5. Quarto conjunto por regra; plano congelado; K3 e K4 no desenvolvimento (suíte 1802, R9 idêntico nos oito corpora); conferência única com os seis critérios aprovados. Evidência em `../v012-integral-evidence/v017-*`.
- 22/12/2026: E1. PR #16 aberta; CI manual #141 em `8056f47`, 8/8; registrada em `evals/qualification/external.json`.
- 22/12/2026: merge `2e3331a` (PR #16); tag `v0.17.0rc1` e pre-release; branch e worktree congelada removidas; seção "Encerramento" registrada.

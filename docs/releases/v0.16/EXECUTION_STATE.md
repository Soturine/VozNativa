# Estado de execução e retomada — v0.16 (aberta em 21/12/2026)

> **Documento de retomada (HANDOFF).** Único estado durável desta rodada. Quem continuar: `git fetch origin`, `git switch evolution/v016-diagnosis-precision`, `git status` limpo, ler a "Fila" e retomar o primeiro item `READY`. Não repetir item `DONE`. A rodada parte do "Encerramento" da [v0.15](../v0.15/EXECUTION_STATE.md#encerramento-21122026). Evidência bruta fica fora do Git, conforme a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | o mesmo da v0.15: rodadas autônomas, sem parar para perguntar; valem as autorizações e proibições da v0.14 |
| Base | `main` `df39c7e` (tag `v0.15.0rc1` em `c86acb4`; depois só o registro do encerramento) |
| Branch | `evolution/v016-diagnosis-precision` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; candidata (tag anotada + pre-release) se houver mudança de produto qualificada; apagar branches integradas desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.15](../v0.15/EXECUTION_STATE.md#estados), incluindo `FRESH_HOLDOUT`.

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| G0 | P0 | abertura: fila, caminho de evidência da CI, branch | DONE | este documento; `docs/releases/v0.16/EXECUTION_STATE.md` em `EVIDENCE_PATHS` com teste |
| G1 | P0 | terceiro conjunto de conferência (notícias e ciência de 2022), escolhido por regra antes de qualquer correção | DONE | regra `d6241d6`, manifestos `0d570dd`; 120 + 120 itens, sem sobreposição com conjuntos anteriores |
| G2 | P0 | plano congelado antes da primeira medida no conjunto novo | DONE | [PLAN](PLAN.md), `bbf12ba` (= código congelado) |
| G3 | P0 | diagnóstico: falsos alarmes do F1 por classe de palavra (preposição, grafia estrangeira, plural latino, símbolo) e o plural em -ia acentuado | FRESH_HOLDOUT | `5ce89e0`; 10 falsos alarmes a menos no desenvolvimento, um deslize real a mais; conferência: nenhum real perdido, falsos 7 → 6 |
| G4 | P0 | gênero: a citação acadêmica com espaços ou narrativa (`( Autor, 1999 )`, `Autor (1999)`) não é lida; 73 de 120 discussões caem em `unknown` e perdem as isenções acadêmicas | FRESH_HOLDOUT | `a8555a7`; `academic` 40 → 62 e 38 → 59 no desenvolvimento, 36 → 53 na conferência; desvio registrado (ft-0062, resumo acadêmico de verdade) |
| G5 | P1 | planner: sigla em maiúsculas não é abreviação de chat ("TB"); estrangeirismo dentro de fórmula ou de nome em inglês | FRESH_HOLDOUT | `762a580`; com o G4, edições ruins não pedidas 38% → 32% (desenvolvimento) e 36,2% → 33,7% (conferência) |
| G6 | P0 | conferência única no conjunto novo: código congelado contra o novo | DONE | os cinco critérios passam; R9 578/578 e 633/633; [AUDIT](AUDIT.md#g6--conferência-única-código-congelado-bbf12ba-contra-o-novo-0d570dd) |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o G1 não o substitui |
| H3 | — | B4 condensação; B9 Codex e Gemini; clítico + verbo em -a/-e ("os acompanha") | BLOCKED (medição; hosts; léxico) | sem léxico verbal, separar "os acompanha" de "os trabalho" seria uma lista de verbos |
| E1 | P0 | qualificação final, CI manual, merge; candidata se houver mudança de produto | DONE | PR #15; CI manual #140 (50941952180) em `1fcd3b7`, 8/8; merge, tag `v0.16.0rc1` e pré-lançamento no fechamento |

## Log

- 21/12/2026: G0. Rodada aberta a partir de `main` `df39c7e`.
- 21/12/2026: G1–G6. Terceiro conjunto por regra; plano congelado; G3–G5 no desenvolvimento (suíte 1788, R9 idêntico nos seis corpora); conferência única com os cinco critérios aprovados. Evidência em `../v012-integral-evidence/v016-*`.
- 21/12/2026: E1. PR #15 aberta; CI manual #140 em `1fcd3b7`, 8/8; registrada em `evals/qualification/external.json`.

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
| Autorizado | branch, PR, CI manual final, merge e push na `main`; apagar a branch e as worktrees desta rodada; tag `v0.23.0rc1` e pre-release depois da CI verde e do merge ("pode publicar também a tag e a pre-release", 23/12/2026) |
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
| T1 | P0 | décimo conjunto, por regra antes de qualquer texto: notícias e ciência como antes, mais dois estratos dirigidos (futebol, e artigos com nome científico repetido), para que a conferência tenha os casos | DONE | regra em `4197fbd`; manifestos em `6e4974d`, `20f5fd2`, `0072286` e `01ce304`. `species` parou em 3 dos 20 artigos, no limite fixado |
| T2 | P0 | plano congelado antes da primeira medida | DONE | [PLAN.md](PLAN.md), `d9aab7e` |
| T3 | P0 | nome científico repetido ("Coturnix coturnix"): a correção automática não pode apagar metade do nome | DONE | `dc501b0`; confirmado na conferência ([AUDIT.md](AUDIT.md)) |
| T4 | P0 | placar, escala e medida escritos "1x0", "6x1", "10x15" | DONE | idem |
| T5 | P1 | clítico depois de nome divino, antes de subjuntivo de desejo ("Deus os abençoe") | DONE | idem |
| T6 | P0 | conferência única: código congelado contra o novo | DONE | `d9aab7e` contra `dc501b0`; nenhum critério falhou; [AUDIT.md](AUDIT.md) |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| H3 | — | herdados sem mudança: B4 condensação; B9 Codex e Gemini; composto sem hífen com substantivo; P3 do planner com uma pista fraca sozinha; fontes licenciadas de conversa, comunidades digitais e regionalidade entre 1889 e 1994 | BLOCKED (medição; hosts; léxico; fonte) | herdado |
| E1 | P0 | qualificação final, CI manual e merge | DONE | PR #27 → `main` `6c9074d`; CI manual #148 (8/8, `602bf8e`); tag `v0.23.0rc1` e pre-release |

## Encerramento (23/12/2026)

Trabalho encerrado e integrado. Resultado: candidata `0.23.0rc1`, não a 1.0 estável.

| Item | Estado |
|---|---|
| Merge | PR #27 → `main` `6c9074d`; a diferença para a cabeça conferida pela CI manual #148 (8/8, `602bf8e`) está só em caminhos de evidência |
| Tag e release | tag anotada `v0.23.0rc1` em `6c9074d`, autorizada pelo mantenedor; [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.23.0rc1); Latest continua `v0.10.0`; sem PyPI |
| Branches e PRs | branch da rodada apagada (remota e local); as duas worktrees da rodada removidas; nenhum PR aberto |
| Conjuntos | o décimo conjunto (`news-tenth`, `science-2015`, `football`, `species`) passa a ser desenvolvimento; uma próxima conferência precisa de conjunto novo |
| Próxima rodada | não aberta |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas e separam a candidata da 1.0.
2. **Achado mais sério da conferência**, sem correção: em "relacionadas à escolar" ("psicologia" subentendida), a correção automática tira uma crase certa. Cumpre o critério de entrada.
3. **Outros padrões registrados**, um caso cada e só como sugestão: "as fdp" (sigla em minúsculas), "Ações como estas mantém" (explicação errada), "fizeram um minuto de silêncio" e "por muitos está".
4. **Só com teste sintético:** nome científico repetido no começo da frase.
5. **Falta fonte licenciada:** conversa espontânea, comunidades digitais e regionalidade entre 1889 e 1994.
6. **Herdados sem mudança:** B4; B9; composto sem hífen com substantivo; P3 do planner com uma pista fraca sozinha.

## Log

- 23/12/2026: T0. Rodada aberta a partir de `main` `a30e665`, a pedido do mantenedor.
- 23/12/2026: T2 a T5. Plano congelado em `d9aab7e`; as três correções em `dc501b0`, com teste vermelho antes; suíte 1914 passed.
- 23/12/2026: o mantenedor autorizou encerrar a rodada depois da CI e publicar a tag e a pre-release.
- 23/12/2026: T1 e T6. Conferência única nos quatro conjuntos: nenhum critério falhou, e nenhuma correção veio depois. O achado mais sério fica registrado: a correção automática tira a crase certa de "relacionadas à escolar".
- 23/12/2026: CI manual #148 em `602bf8e`, 8/8; registrada em `evals/qualification/external.json`.
- 23/12/2026: merge `6c9074d` (PR #27); tag `v0.23.0rc1` e pre-release publicadas; branch e worktrees removidas; seção "Encerramento" registrada.

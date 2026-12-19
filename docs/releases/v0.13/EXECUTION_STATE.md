# Estado de execução e retomada (rodada integral v0.12 → 1.0)

> **Documento de retomada (HANDOFF).** Único estado durável da rodada; não há segundo arquivo de estado. Quem continuar: `git fetch origin`, `git switch evolution/integral-voznativa-v1`, conferir `git status` limpo e o HEAD abaixo, ler a "Fila" e retomar o primeiro item `pronto`. Não repetir CP aceito. Evidência bruta (logs, julgamentos, relatórios com caminhos locais) fica fora do Git, em `../v012-integral-evidence/` ao lado do checkout; aqui entram só agregados.

## Identidade da rodada

| Item | Valor |
|---|---|
| Missão | integral v0.12 → v0.13 → v0.14 → prontidão 1.0 (ordem do mantenedor, 19/12/2026) |
| Base | `6641330` (PR #7, 0.12.0rc1); `main` `ac3b74e` |
| Branch | `evolution/integral-voznativa-v1` (publicada; PR #9 draft) |
| Host | Claude Code 2.1.317, VS Code, Windows 10, Python 3.12.6 |
| Worktree limpa da base | `../v012-integral-base` (detached `16a1d69`), só leitura durante a suíte |
| Efeitos externos | branch publicada (`7160406`, conferido com `git ls-remote`); PR #9 em draft para `main` (integradora; #7 e #8 continuam abertas); 24 chamadas de juiz pela assinatura (`claude -p`, haiku), sem custo extra; nenhuma tag, release, CI remoto ou merge |

## Checkpoints

| CP | Estado | Commit | Evidência |
|---|---|---|---|
| CP0 reconciliação, baseline | concluído | `16a1d69`, `7b1a279` | [`PLAN.md`](PLAN.md); baseline em [`AUDIT.md`](AUDIT.md) |
| CP1 VN-B seleção | concluído (FIXED) | `85e4a0e` | `evals/test_v013_candidate_selection.py` |
| CP1 VN-C juiz preguiçoso | concluído (FIXED; sonda live 24 chamadas) | `8f26c90` | `evals/test_v013_judge_inventory.py` |
| CP1 VN-A inventário | concluído (MANTIDO) | — | [`AUDIT.md`](AUDIT.md) |
| CP2 V105-GAP-23 | concluído (EXPLAINED) | — | [`AUDIT.md`](AUDIT.md) |
| CP3 leitura de outras partes do DOCX | concluído (TESTED_LOCAL; Word real n=1) | `0eec64e` | `evals/test_v013_docx_other_parts.py` |
| CP11 R9 na candidata + determinismo | concluído | `13f852b` | [`AUDIT.md`](AUDIT.md) |

Suíte na candidata (árvore de trabalho igual a `13f852b`): 1.586 testes, 1.583 aprovados, 3 pulados, 0 falhas; gates locais congelados PASS. Mutação dirigida dos guards novos: 6/6 mortos.

## Fila (por prioridade)

| # | Item | Estado | Próxima ação |
|---|---|---|---|
| 1 | `qualify --scope release --offline` em worktree limpa | FEITO em `5b283a1` (`dirty` false): 10 gates locais PASS (inclui sdist → wheel → venv); 1.586 testes, 1.583 aprovados, 3 pulados, 0 falhas; `INCOMPLETE` (código 3) só por `review:pty`, CI offline, holdout e revisão humana | repetir só se código mudar |
| 2 | push da branch de integração | FEITO (gate de privacidade PASS, 11 commits, 0 achados); PR #9 draft | próximos pushes: `privacy_gate --base origin/evolution/integral-voznativa-v1` antes |
| 3 | ledger: ordem temporal e conteúdo trocado sem sinal (AUDIT) | pronto | pares mínimos e controles antes de regra nova |
| 4 | CP9 Observatory com dados v0.11/v0.12/candidata | pronto | estender `scripts/v0105_observatory.py` sem agregar braços incompatíveis |
| 5 | V011-GAP-34 condensação | BLOCKED (precisa conjunto novo e juiz de outro fornecedor; Codex existe na extensão do VS Code) | campanha com regra fixada antes |
| 6 | CP5/CP6/CP7/CP10 corpus novo, regional, voz, campanha ampla | DEFERRED | orçamento de campanha, material consentido, pessoas |
| 7 | CI remoto final, merge, tag, release | BLOCKED (autorização específica) | — |

## Evidência fora do Git

`../v012-integral-evidence/`: `qualify-*.json`, `vnc/` (pares, sonda live, replay), `r9-*.json`, `privacy-*.json`, `mutate.py`, `v012-round-raw/` (cópia dos registros brutos da v0.12, antes só numa pasta temporária: Q03, conferência no Word, R9).

## Bloqueios que dependem de terceiros

- Q05 (exposição histórica, V011-GAP-28): decisão do mantenedor; nenhuma reescrita de histórico.
- Revisão humana cega, holdout independente, falantes/especialistas regionais, corpus de voz consentido: pessoas reais.
- CI remoto final, merge, tag, release: autorização específica.

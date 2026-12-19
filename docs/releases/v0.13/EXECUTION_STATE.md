# Estado de execução e retomada (rodada integral v0.12 → 1.0)

> **Documento de retomada (HANDOFF).** Único estado durável da rodada; não há segundo arquivo de estado. Quem continuar: `git fetch origin`, `git switch evolution/integral-voznativa-v1`, conferir `git status` limpo e o HEAD abaixo, ler a "Fila" e retomar o primeiro item `pronto`. Não repetir CP aceito. Evidência bruta (logs, julgamentos, relatórios com caminhos locais) fica fora do Git, em `../v012-integral-evidence/` ao lado do checkout; aqui entram só agregados.

## Identidade da rodada

| Item | Valor |
|---|---|
| Missão | integral v0.12 → v0.13 → v0.14 → prontidão 1.0 (ordem do mantenedor, 19/12/2026) |
| Base | `6641330` (PR #7, 0.12.0rc1); `main` `ac3b74e` |
| Branch | `evolution/integral-voznativa-v1` (local; push só depois de gate de privacidade e suíte) |
| Host | Claude Code 2.1.317, VS Code, Windows 10, Python 3.12.6 |
| Worktree limpa da base | `../v012-integral-base` (detached `16a1d69`), só leitura durante a suíte |
| Efeitos externos | nenhum push, tag, release, PR ou comentário feito nesta rodada até agora |

## Checkpoints

| CP | Estado | Commit | Evidência |
|---|---|---|---|
| CP0 reconciliação | em andamento | `16a1d69` (merge #8) | [`PLAN.md`](PLAN.md), [`TRACEABILITY.md`](TRACEABILITY.md) |

## Fila (por prioridade)

| # | Item | Estado | Próxima ação |
|---|---|---|---|
| 1 | baseline `qualify --scope release --offline` na base limpa | rodando | ler o relatório e registrar contagens |
| 2 | VN-C: sonda live (haiku × 2) e controle estático | rodando | aplicar o critério do PLAN; implementar ou rejeitar |
| 3 | VN-B: reproduzir com provider estático | pronto | — |
| 4 | VN-A: inventário dos produtores de `critical` | pronto | — |
| 5 | V105-GAP-23: motivo por tentativa / conservadorismo do engine | pronto | — |
| 6 | CP3: leitura de cabeçalho, rodapé, notas, comentários do DOCX | pronto | — |
| 7 | CP9: Observatory com dados v0.11/v0.12 | pronto | — |
| 8 | CP11: suíte, pacote, privacidade, push da branch | depende de 2–7 | — |

## Bloqueios que dependem de terceiros

- Q05 (exposição histórica, V011-GAP-28): decisão do mantenedor; nenhuma reescrita de histórico.
- Revisão humana cega, holdout independente, falantes/especialistas regionais, corpus de voz consentido: pessoas reais.
- CI remoto final, merge, tag, release: autorização específica.

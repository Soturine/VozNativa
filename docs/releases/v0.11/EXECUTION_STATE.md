# Estado de execução da v0.11.0

> Documento de retomada. Quem continuar esta rodada começa por `git fetch --prune`, `git switch dev/v0.11.0` e a seção "Próximo passo".

## Ponto de partida (CP0, conferido ao vivo em 07/12/2026)

| Item | Valor |
|---|---|
| `main` | `e274379` (v0.10.0, CI #132 8/8) |
| PR #4 | `52395e1`, aberto; integração pendente de ação do mantenedor |
| PRs #5/#6 | `97c9650`/`55014e1`, drafts; incorporados por merge na `dev/v0.11.0` |
| Base de trabalho | `8e6fa11` (`dev/v0.11.0`) |
| Suíte na base | 1.188 OK, 2 pulados |

## Checkpoints

| CP | Estado | Commit | Evidência |
|---|---|---|---|
| CP0 reconciliação | concluído | `f9b54d8` | `PLAN.md` (Q01–Q13 e orçamento congelados), `TRACEABILITY.md` (alocação de todos os IDs), `AS_IS.md`, `evals/v011/diagnose_cases.json` congelado (sha256 `c1c3d979…`) |
| CP2 corpus privado (contrato) | implementado, testado localmente | (lote local) | `voznativa/corpus/private.py`, 22 testes; nenhum corpus privado usado |
| CP5 linguística determinística | parcial | (lote local) | `nos_agreement` (casos 22/22), correferência (`V011-GAP-03`), `plan --mode` (causa do V105-GAP-16) |
| CP6 registro por tentativa | registro concluído; comportamento OPEN | (lote local) | `decision`/`issues`/`judge_reasons` por tentativa; harness grava `attempts` |
| CP13 `provider-env minimal` | concluído | (lote local) | padrão trocado, migração documentada |

## Regras da rodada

Identidade Git do mantenedor, sem coautoria de IA nem trailers; sem force push; sem reescrita de histórico; CI remota só no fechamento, por `workflow_dispatch`, no SHA qualificado; merge, tag e release só com autorização explícita; nenhum material privado em Git, logs, PR ou Observatory.

## Próximo passo

1. Commitar o lote local (suíte completa e `qualify --offline` verdes, `privacy_gate` no intervalo).
2. CP8/CP9: campanha live com itens reconstruídos dos textos T01–T12 do Observatory (hash conferido com `item_sha256`) fora do repositório; braços A1_direct, A2_skill (0.10.5 × 0.11), A3_engine; 2 repetições; juiz de outro fornecedor (Codex). Holdouts da v0.10.5 intocados (decisão D-03).
3. Piloto de voz (CP4) com domínio público, requisições seriais e espaçadas ao Wikisource (houve 429 na primeira tentativa).
4. DOCX no Word (Q08), hosts (CP10), dogfood (CP11), Observatory (CP12), desempenho e pacote (CP13), docs (CP14), qualificação (CP15).

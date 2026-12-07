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
| CP8 campanha de desenvolvimento | concluída | `2c265ac` | T01–T12 × 2, 5 braços, juiz Codex cego com âncoras e duas ordens; ablações T01/T06/T07; `AUDIT.md` |
| Auditoria A-02 (precisão do gate) | medida e implementada | `daf0dab`, `2c265ac` | 711 alertas rotulados; alertas `major` viram perguntas ao juiz |
| A-11 negação crítica | implementada | `db58957` | críticos de negação 15 → 0 sem perder violação; flips plantados 72 → 81 de 112 |
| CP9 campanha prospectiva interna | concluída (1ª rodada) | `f135468` | P01–P10 × 2, 6 braços; achados A-12, A-17, A-18 |
| A-12 PROOFREAD delega erro confirmado | implementada | `55a482f` | P10 |
| A-17 juiz recebe o pedido | implementada | `0c3f164` | P08; reexecução dos braços do engine em andamento |
| Qualificação do juiz por controles | concluída | `df96e8d` | 37/38 violações plantadas, metamórfico 10/10, repetição 0,07–0,30 |
| CP11 dogfood | parcial | `3e59ff0`, `f135468` | Assertiva estático e com execução (cobertura medida), Derivanta Engine `inspect`, Framework aplicado ao juiz; VozNativa sobre os docs do Assertiva/Derivanta ainda não |

## Regras da rodada

Identidade Git do mantenedor, sem coautoria de IA nem trailers; sem force push; sem reescrita de histórico; CI remota só no fechamento, por `workflow_dispatch`, no SHA qualificado; merge, tag e release só com autorização explícita; nenhum material privado em Git, logs, PR ou Observatory.

## Próximo passo

1. Medir A-11, A-12 e A-17 em execução real: reexecução dos braços `A3_engine` e `A3_engine_judged` no conjunto prospectivo no `HEAD` (rótulo `v011k`, fora do repositório) e julgamento com `scripts/v011_judge.py`.
2. A-18 (Skill v0.11 com mais erro crítico julgado em P03/P07): mais repetições e ablação com e sem `--mode`, antes de qualquer conclusão.
3. `span_missing`/`span_added` críticos (precisão 0,06 e 0): mesmo método de A-11 (rótulos, replay, controle plantado), começando por P06.
4. V011-GAP-13 (registro desconhecido tratado como formal): decidir com o mantenedor entre o agente declarar o registro e mudar o padrão.
5. Piloto de voz (CP4), DOCX no Word (Q08), hosts (CP10), dogfood do VozNativa sobre os docs do Assertiva e do Derivanta (CP11), Observatory (CP12), desempenho e pacote (CP13), docs, README, ROADMAP, CHANGELOG e versão (CP14), qualificação e relatório final (CP15).
6. Pendências do mantenedor: caminho pessoal em 5 logs de integração publicados (`evals/integration/2026101*`), sem reescrita de histórico; autorização de merge, tag e release.

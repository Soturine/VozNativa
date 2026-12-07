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
| CP11 dogfood | parcial | `3e59ff0`, `f135468` | Assertiva estático e com execução (cobertura medida), Derivanta Engine `inspect`, Framework aplicado ao juiz; gaps registrados upstream (Assertiva#18, Derivanta#20); triagem KEEP no ledger do Engine pendente; VozNativa sobre os docs do Assertiva/Derivanta ainda não |
| A-19 span por forma | implementada e revista | `261f2be`, `e6d36f2` | aspas, numeral, sigla, grafia; revisão por contraste ("Não, espere") |
| A-20 cobertura `corpus/prepare`/`verify` | implementada | `261f2be` | 19 testes, 7 mutantes mortos |
| A-21 instrumento de replay | implementado | `5c24d84` | impressão digital estável, reconstrução 120/120, controle negativo |
| A-22 papel do "não"; acento em citação | implementado | `e6d36f2` | `negation_role_changed`, `quote_form_changed` |
| A-23 omissão autorizada | implementada e qualificada | `bf834e3`, `102af54` | contrato de modo + trecho citado + texto mais curto; controles reais 0 aceitação falsa em 24 |
| A-24 pedido lido pelo redator | implementado | `bf834e3` | P01; `pedido` como texto livre |
| A-25 testes herdados (varredura) | parcial | `102af54` | cegamento aleatório agora testado; varredura de oráculos fracos |
| Prospectiva 2 (P11–P15) | congelada; em execução | `a5d5140` | autores e obras novos; não é holdout independente |

## Regras da rodada

Identidade Git do mantenedor, sem coautoria de IA nem trailers; sem force push; sem reescrita de histórico; CI remota só no fechamento, por `workflow_dispatch`, no SHA qualificado; merge, tag e release só com autorização explícita; nenhum material privado em Git, logs, PR ou Observatory.

## Próximo passo

1. Analisar as duas execuções em andamento (fora do repositório): reexecução dos braços do engine em P01–P04, P06–P10 no `102af54` (rótulo `v011m`; regressão e correção de A-23/A-24, **não** holdout) e a campanha P11–P15 (rótulo `v011n`, 4 braços, mais a Skill da v0.10.5). Julgar ambas com `scripts/v011_judge.py` (cego, duas ordens) e registrar no AUDIT.
2. P06 (Lei Áurea): críticos restantes são entidade falsa por maiúscula antiga ("Faz", "Revogam", "Ella") e grafia fora da chave ("Princeza", "Magestade"); `IMPROVE`, só com textos históricos novos rotulados, não com P06.
3. A-18 (Skill v0.11 com mais erro crítico em P03/P07): mais repetições e ablação com e sem `--mode`.
4. Leitura semântica, arquivo a arquivo, dos testes herdados, dos dados de produto (marcadores, padrões, gírias, packs), benchmarks e prompts (`NOT_EXAMINED`); a varredura mecânica de A-25 não substitui essa leitura.
5. Registrar as decisões KEEP do Derivanta Engine no ledger de triagem (`compare --triage`).
6. V011-GAP-13 (registro desconhecido tratado como formal): decisão do mantenedor.
7. Piloto de voz (CP4), DOCX no Word (Q08), hosts (CP10), dogfood do VozNativa sobre os docs do Assertiva e do Derivanta (CP11), Observatory (CP12), desempenho e pacote (CP13), docs, README, ROADMAP, CHANGELOG e versão (CP14), qualificação e relatório final (CP15).
8. Pendências do mantenedor: caminho pessoal em 5 logs de integração publicados (`evals/integration/2026101*`); intake por PR na Assertiva (dispara o CI dela); autorização de merge, tag e release.

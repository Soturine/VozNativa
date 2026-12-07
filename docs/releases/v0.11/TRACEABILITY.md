# Rastreabilidade da v0.11.0

> Visão única do ciclo: cada ID do PR #5 (VN-E01–E10) e do PR #6 (VN-L01–L35, famílias T01–T35, critérios Q01–Q13) com classificação no baseline, alocação, dono real no código, gate e estado. Alocação feita no CP0 (07/12/2026), antes de mudar comportamento. A família de teste `Tnn` é a do requisito `VN-Lnn` (mesmo número, como no PR #6).
>
> **Classificação no baseline** (`8e6fa11`): EXISTING (já existe e funciona no escopo), PARTIAL (existe com lacuna conhecida), REPRODUCED (gap reproduzido nesta rodada), UNKNOWN (não verificado ainda), NEW (não existe).
> **Alocação**: `0.11` entrega; `0.11 piloto` (escopo restrito, sem afirmação de cobertura); `0.11 qualif.` (medição/qualificação, não feature); `0.12`, `0.13`, `0.14`, `1.0` (adiado, com motivo).
> **Estado** (atualizado a cada CP): NOT_RUN, IMPLEMENTED, TESTED_LOCAL, TESTED_LIVE, QUALIFIED, PARTIAL, BLOCKED, DEFERRED.

## VN-E01–E10 (PR #5)

| ID | Base | Alocação | Dono real | Gate | Estado | Nota |
|---|---|---|---|---|---|---|
| VN-E01 reconciliar #4 | PARTIAL | 0.11 | `docs/releases/v0.10.5/`, `dev/v0.11.0` | Q01/Q13 | IMPLEMENTED | base D-01; R1–R18 intocados; integração depende do mantenedor |
| VN-E02 avaliação semântica independente | NEW | 0.11 qualif. | `scripts/v0105_judge.py` (juiz), novo braço de juiz Codex | Q10/Q03 | NOT_RUN | humano: NOT_RUN salvo pessoas reais |
| VN-E03 meta-avaliação e mutação de evidência | PARTIAL | 0.11 | `voznativa/compare.py`, `evals/`, mutação do harness | Q02/Q12 | NOT_RUN | campanha offline v0.10.5 é a base |
| VN-E04 contexto aberto e roteamento | PARTIAL (GAP-18) | 0.11 qualif. | `voznativa/router.py`, `task_context.py` | Q07 | NOT_RUN | estratificar unknown por tamanho; sem marcadores fixos |
| VN-E05 documentos nativos | PARTIAL | 0.11 piloto → 0.12 | `voznativa/docx.py`, `pdf.py`, `document.py` | Q08 | NOT_RUN | render no Word agora possível |
| VN-E06 identidade e ativação | PARTIAL (GAP-01) | 0.11 qualif. | `SKILL.md`, `scripts/v0105_host_session.py`, `scripts/install_skill.py` | Q06 | NOT_RUN | Claude Code + Codex; Gemini ausente |
| VN-E07 metamórfico/diferencial | PARTIAL | 0.11 | `scripts/v0105_offline_campaign.py` | Q02 | NOT_RUN | corpus local da v0.10.5 não está nesta máquina; reconstruir só a parte pública |
| VN-E08 durabilidade/custo | EXISTING (checkpoint em `engine.rewrite_document`) | 0.11 qualif. | `voznativa/engine.py`, `longform.py` | Q08/Q12 | NOT_RUN | falha injetada a verificar |
| VN-E09 governança de corpus | PARTIAL (público) / NEW (privado) | 0.11 | `voznativa/corpus/policy.py`, novo contrato privado | Q05 | NOT_RUN | |
| VN-E10 interoperabilidade do ecossistema | PARTIAL | 0.11 qualif. | dogfood Assertiva/Derivanta | Q11 | NOT_RUN | |

## VN-L01–L35 (PR #6) com família T

| ID | Prio | Base | Alocação | Dono real | Gate | Estado |
|---|---|---|---|---|---|---|
| VN-L01 reconciliar #4/#5/#6 | P0 | PARTIAL | 0.11 | este diretório | Q01/Q13 | IMPLEMENTED |
| VN-L02 Skill agent-led, identidade e fluxo | P0 | PARTIAL (GAP-01/17) | 0.11 | `SKILL.md`, harness de host | Q06 | NOT_RUN |
| VN-L03 engine local sem chave/rede | P0 | EXISTING | 0.11 qualif. | `voznativa/cli.py`, `onboarding.py` (`doctor`/`demo`) | Q12 | NOT_RUN |
| VN-L04 TaskContext aberto | P0 | PARTIAL (GAP-18) | 0.11 qualif. | `task_context.py`, `router.py` | Q03/Q07 | NOT_RUN |
| VN-L05 ortografia, acento, hífen, pontuação | P1 | PARTIAL | 0.11 | `diagnose.py`, `ptbr.py` | Q04 | NOT_RUN |
| VN-L06 morfologia, concordância, regência, crase, pronomes | P1 | PARTIAL | 0.11 | `diagnose.py` (`_grammar`) | Q04 | NOT_RUN |
| VN-L07 semântica, discurso, papéis, correferência | P0 | PARTIAL (V09-GAP-05/V08-GAP-19) | 0.11 | `compare.py`, `ledger.py`, `discourse.py` | Q02 | NOT_RUN |
| VN-L08 literatura, retórica, escolha autoral | P1 | PARTIAL | 0.11 | `longform.literary_policy`, `diagnose.py` | Q04 | NOT_RUN |
| VN-L09 diagnóstico fundamentado e ensino | P1 | PARTIAL | 0.11 piloto | `diagnose.py` (campos), `SKILL.md` | Q04 | NOT_RUN |
| VN-L10 NO_CHANGE correto; edição quando exigida | P0 | PARTIAL (GAP-16/23) | 0.11 | `planner.py`, `engine.py` | Q03/Q04 | NOT_RUN |
| VN-L11 preservação global e orçamento de correções | P0 | PARTIAL (GAP-23) | 0.11 | `engine._rewrite` (registro por tentativa) | Q02/Q08 | NOT_RUN |
| VN-L12 atlas lógico de atestações | P1 | PARTIAL (`regional.py`, packs) | 0.11 piloto → 0.13 | `voznativa/regional.py`, `data/regional_packs/` | Q07 | NOT_RUN |
| VN-L13 polissemia e morfologia dialetal | P1 | UNKNOWN | 0.11 piloto → 0.13 | idem + `diagnose.py` | Q07 | NOT_RUN |
| VN-L14 inteligência histórica e ortografia | P1 | PARTIAL (`router.infer_time_of_text`, `temporal.py`) | 0.11 piloto → 0.13 | `router.py`, `temporal.py`, `diagnose.py` | Q07 | NOT_RUN |
| VN-L15 oralidade, prosódia, comunidades | P1 | PARTIAL (`community.py`) | 0.13 | — | Q07 | DEFERRED: exige fontes de fala e falantes revisores |
| VN-L16 Knowledge Registry/Watcher | P0 | EXISTING (propose-only) | 0.11 qualif. | `knowledge.py`, `watcher.py` | Q05/Q07 | NOT_RUN (teste de injeção a confirmar) |
| VN-L17 governança de corpus privado | P0 | NEW | 0.11 | novo `voznativa/corpus/private.py` | Q05 | NOT_RUN |
| VN-L18 ingestão normalizada e mapa de origem | P1 | PARTIAL (`corpus/processing.py`) | 0.11 piloto | `corpus/processing.py`, contrato privado | Q05/Q08 | NOT_RUN |
| VN-L19 splits por obra/autor | P0 | PARTIAL (`registry.independent_groups`) | 0.11 | contrato privado | Q01/Q05/Q10 | NOT_RUN |
| VN-L20 Voice Profile/Drift calibrado | P1 | PARTIAL (`profile.py`, `drift.py`, "uncalibrated") | 0.11 piloto | `profile.py`, `drift.py` | Q03/Q05 | NOT_RUN |
| VN-L21 proteção científica | P0 | PARTIAL (claims, modalidade) | 0.11 qualif. | `compare.py` | Q02 | NOT_RUN |
| VN-L22 citações, referências, fórmulas, estrutura | P1 | PARTIAL (`references.py`, `spans.py`) | 0.11 qualif. → 0.12 | `references.py`, `spans.py` | Q02/Q08 | NOT_RUN |
| VN-L23 descoberta de template e vigência de norma | P1 | PARTIAL (`standards.py`) | 0.12 | `standards.py` | Q07/Q08 | DEFERRED: exige pesquisa de fontes primárias por destino; contrato atual mantido |
| VN-L24 layout e preservação documental | P1 | PARTIAL (`docx.py`) | 0.11 piloto (render Word) → 0.12 | `docx.py` | Q08 | NOT_RUN |
| VN-L25 documento longo: checkpoint, atomicidade, custo | P0 | EXISTING | 0.11 qualif. | `engine.rewrite_document` | Q08/Q12 | NOT_RUN |
| VN-L26 recibo de proveniência | P1 | EXISTING (`provenance`) | 0.11 qualif. | `engine.py`, `integrity.py` | Q01/Q05 | NOT_RUN |
| VN-L27 comparação real com IA pura e baselines | P0 | PARTIAL | 0.11 qualif. | harness live | Q03/Q10 | NOT_RUN |
| VN-L28 juízo humano cego e independência | P0 | PARTIAL (`blind.py`, D-03) | 0.11 qualif. | `blind.py`, `judge.py` | Q10 | NOT_RUN |
| VN-L29 benchmark de detectores isolado | P1 | EXISTING (LIVE_NOT_RUN) | 0.11 qualif. | `scripts/detector_bench.py`, `evals/external_detection/` | Q09 | NOT_RUN |
| VN-L30 pesquisa competitiva e licenças | P1 | PARTIAL (`docs/releases/v0.10/RESEARCH_REGISTER.md`) | 0.11 | `RESEARCH.md` desta pasta | Q05/Q12 | NOT_RUN |
| VN-L31 Observatory e Context Studio | P1 | EXISTING (Observatory) / NEW (Studio) | Observatory 0.11 qualif.; Studio 0.14 | `scripts/v0105_observatory.py` | Q01/Q12 | NOT_RUN |
| VN-L32 dogfood recíproco | P0 | PARTIAL | 0.11 qualif. | Assertiva, Derivanta | Q11 | NOT_RUN |
| VN-L33 UX e compatibilidade | P1 | PARTIAL | 0.11 (`--provider-env minimal`) → 0.14 | `cli.py`, `providers.py`, `config.py` | Q06/Q12 | NOT_RUN |
| VN-L34 segurança, regressão, mutação, performance | P0 | EXISTING | 0.11 qualif. | `scripts/qualify.py` | Q05/Q12 | NOT_RUN |
| VN-L35 release e documentação canônica | P0 | PARTIAL | 0.11 | README, ROADMAP, CHANGELOG, este diretório | Q13 | NOT_RUN |

## Q01–Q13

Condições, comandos e pisos em [`PLAN.md`](PLAN.md#critérios-de-qualificação-q01q13-congelados). Estado corrente em [`RELEASE_QUALIFICATION.md`](RELEASE_QUALIFICATION.md) (criado no fechamento).

## Gaps herdados da v0.10.5 (IDs completos)

| ID | Estado herdado | Tratamento na v0.11 |
|---|---|---|
| V105-GAP-01 fluxo pulado | PARTIAL | reproduzir com a Skill atual em Claude Code e Codex; VN-L02 |
| V105-GAP-16 Skill conservadora | OPEN → NO_MEASURABLE_GAIN | medir de novo com juiz de outro fornecedor; VN-L10/L27 |
| V105-GAP-17 preservação afirmada sem prova | PARTIAL | idem, com leitura das entregas; VN-L02 |
| V105-GAP-18 roteador `unknown` 260/427 | ACCEPTED_RISK | análise estratificada; sem marcadores fixos; VN-L04 |
| V105-GAP-22 falso verde de verbo | FIXED no caso observado | não reabrir sem regressão |
| V105-GAP-23 engine conservador; sem registro por tentativa | OPEN | registrar cada tentativa (quem rejeitou, achados, motivo do juiz); depois reclassificar com execução real; VN-L11 |
| V09-GAP-05 / V08-GAP-19 correferência e troca de papéis | herdado, sem trabalho na v0.10.5 | reproduzir com pares mínimos; VN-L07 |
| `--provider-env minimal` como padrão | prometido para 0.11 no código e no ROADMAP | VN-L33, com migração |

Os demais V105-GAP estão FIXED com vermelho→verde e não são reabertos sem evidência de regressão.

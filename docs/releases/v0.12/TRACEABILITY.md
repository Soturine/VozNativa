# Rastreabilidade da v0.12.0

> Matriz única do ciclo. Estado **atual** de cada ID (não o do CP0 da v0.11), com evidência e versão responsável. A matriz da v0.11 ([`../v0.11/TRACEABILITY.md`](../v0.11/TRACEABILITY.md)) fica como histórico. Estados: PASS, PARTIAL, FAIL, NOT_RUN, BLOCKED, DEFERRED, N/A. "Rodada" = o que esta versão entrega; o resto tem destino.
>
> Base: `ac3b74e` (rc1). A coluna "Evidência" aponta o teste, o comando ou o documento; contagem de arquivos não é cobertura semântica.

## Pacotes VN12

| ID | Estado | Evidência | Nota |
|---|---|---|---|
| VN12-01 reconciliação | PASS | [`PLAN.md`](PLAN.md), esta matriz, errata da v0.11, GAP-36 corrigido para OPEN | intake de `23e12f3`, `038a2ba`, parte de `0259dab` |
| VN12-02 qualidade editorial | PARTIAL | [`QUALIFICATION.md`](QUALIFICATION.md): GAP-36 FIXED (`94ce643`), quebra de linha (`77b1758`), Q04 PASS no R9 local | GAP-34 OPEN sem nova campanha; Q03 medido: GAIN sobre o modelo, NO_MEASURABLE_GAIN sobre a v0.10.5 |
| VN12-03 leitura native-first | PASS | D4, D5 (`1328fe9`, `evals/test_v012_documents.py`) | sem OCR; visual nunca declarado completo |
| VN12-04 DOCX seguro | PASS | D1–D3, D6; Word 16 real ([`word_check.json`](word_check.json)) | Track Changes nativo não implementado |
| VN12-05 qualificação e UX | PARTIAL | Q02, Q09, Q12 PASS em `a6c90fc`; Q05, Q06 e Q10 PARTIAL; Q03 e Q11 PASS; SKILL com um fluxo (`eb3686a`) | decisão `0.12.0rc1`; CI final no fechamento |
| VN12-06 templates e ciência | DEFERRED → v0.12.x/0.13 | — | P1 sem orçamento depois do P0 |
| VN12-07 voz autoral (Q07) | DEFERRED → v0.13 | — | P1; sem material autorizado nem avaliação nesta rodada |
| VN12-08 Observatory | DEFERRED → v0.12.x | — | o Observatory publicado continua o da v0.10.5, identificado como histórico |

## VN-E01–E10 (PR #5)

| ID | Estado atual | Destino |
|---|---|---|
| E01 reconciliar #4 | PASS (integrado na rc1, `ac3b74e`) | — |
| E02 avaliação semântica independente | PARTIAL: juiz de outro fornecedor (`codex exec`) rodou na v0.11 e na campanha Q03 desta rodada; humano NOT_RUN | 1.0 |
| E03 meta-avaliação e mutação | PARTIAL: mutantes dos guards da v0.11 12/12; guards novos desta rodada em QUALIFICATION | rodada |
| E04 contexto aberto | PARTIAL (V105-GAP-18 aceito) | v0.13 |
| E05 documentos nativos | rodada (VN12-03/04) | — |
| E06 identidade e ativação | PARTIAL: Claude Code nesta rodada; Codex/Gemini NOT_RUN | v0.14 |
| E07 metamórfico/diferencial | rodada: campanha offline de perturbações no corpus local (R9/Q04) | — |
| E08 durabilidade/custo | PASS herdado (Q08 da v0.11) + D3 desta rodada | — |
| E09 governança de corpus | PARTIAL: contrato privado testado; Q05 histórico pendente do mantenedor | mantenedor |
| E10 ecossistema | DEFERRED (VN12-08, dogfood recíproco) | v0.12.x |

## VN-L01–L35 / T01–T35 (PR #6)

| IDs | Estado atual | Destino |
|---|---|---|
| L01, L35 reconciliação e documentação | rodada | — |
| L02 Skill agent-led | PARTIAL: SKILL simplificada nesta rodada; sessão real no Claude Code | v0.14 (outros hosts) |
| L03 engine sem chave/rede | PASS (`doctor`, `demo`, Q09) | — |
| L04 TaskContext aberto | PARTIAL (GAP-18 aceito) | v0.13 |
| L05, L06, L09 ortografia, gramática, diagnóstico | PARTIAL: Q04 medido no corpus local; GAP-14 OPEN por decisão | v0.12.x |
| L07, L21 semântica, proteção científica | PARTIAL: Q02 verde; GAP-34/36 | v0.12.x |
| L08 literatura | PARTIAL | v0.13 |
| L10, L11 NO_CHANGE, orçamento de correções | PARTIAL (V105-GAP-23 comportamento OPEN) | v0.12.x |
| L12–L15 atlas, dialeto, história, oralidade | DEFERRED | v0.13 |
| L16 Knowledge Watcher | PASS herdado (propose-only) | — |
| L17–L19 corpus privado, ingestão, splits | PARTIAL (contrato testado com fixtures; nenhum corpus privado usado) | v0.13 |
| L20 Voice Profile | DEFERRED (Q07) | v0.13 |
| L22 citações, fórmulas, estrutura | rodada (preservação no DOCX; equações e campos protegidos) | — |
| L23 templates e normas | DEFERRED (VN12-06) | v0.12.x/0.13 |
| L24, L25 layout, documento longo | rodada (D1–D3; render no Word) | — |
| L26 proveniência | PASS herdado | — |
| L27, L28 baselines, juízo humano | PARTIAL: baselines B0/B3 medidos no Q03; juízo humano NOT_RUN (sem pessoas) | 1.0 |
| L29 detectores isolados | PASS (Q09) | — |
| L30 pesquisa e licenças | rodada ([`RESEARCH.md`](RESEARCH.md)) | — |
| L31 Observatory/Studio | DEFERRED | v0.12.x / v0.14 |
| L32 dogfood recíproco | DEFERRED | v0.12.x |
| L33 UX e compatibilidade | rodada (D6) | v0.14 |
| L34 segurança, regressão, performance | rodada (Q12) | — |

## VO-01–05 (proposta `ADAPTIVE_ASSURANCE_RESEARCH_20261207`)

| ID | Estado | Onde |
|---|---|---|
| VO-01 autoridade dos sinais | PARTIAL (quatro níveis da v0.11; GAP-36) | VN12-02 |
| VO-02 auditoria de testes e dados | PASS herdado (113 testes, 58 dados lidos na v0.11); incremental nesta rodada | — |
| VO-03 contexto, voz, regional, templates | DEFERRED | v0.13 |
| VO-04 Skill e qualidade editorial | PARTIAL: Q03 mostra ganho sobre o modelo sozinho e nenhum sobre a v0.10.5; sem humano | 1.0 |
| VO-05 privacidade, documentos, integração | rodada (D1–D5, privacidade) | — |

## Q01–Q13 (critérios congelados da v0.11)

Estado final por SHA em [`QUALIFICATION.md`](QUALIFICATION.md).

## Gaps herdados

| ID | Estado | Destino |
|---|---|---|
| V011-GAP-36 | FIXED em `94ce643`: substituição no lugar é pergunta; inserção, retirada, troca e frase nova continuam falha; `mod-006` intacto | — |
| V011-GAP-34 | OPEN: bloco rejeitado (A-33) não é reintroduzido; a hipótese "o que fica não muda" exige conjunto novo e juiz | v0.12.x |
| V011-GAP-14, 26 | OPEN por decisão (sem lista ampliada) | v0.12.x com textos novos |
| V105-GAP-23 (comportamento) | OPEN | v0.12.x |
| V105-GAP-18 | ACCEPTED_RISK | v0.13 |
| `privacy_gate` com localização de achados | backlog (intake de `0259dab` adiado) | v0.12.x |

## Backlog (uma linha por item novo; sem frente nova nesta rodada)

| Item | Evidência | Prioridade | Dono | Versão |
|---|---|---|---|---|
| Localizar achados do privacy gate sem ecoar valor | `0259dab` local; conflito com o gate da v0.11 | P2 | `scripts/privacy_gate.py` | v0.12.x |
| Replay das 277 saídas reais da v0.11 | arquivos fora desta máquina | P2 | harness | quando os dados voltarem |

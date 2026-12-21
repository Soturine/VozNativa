# Matriz de promessas históricas (v0.14)

Toda promessa registrada nas matrizes da v0.12 ([`../v0.12/TRACEABILITY.md`](../v0.12/TRACEABILITY.md)) e da 0.13 ([`../v0.13/TRACEABILITY.md`](../v0.13/TRACEABILITY.md), [`../v0.13/EXECUTION_STATE.md`](../v0.13/EXECUTION_STATE.md)), os nove gates da 1.0 do [`ROADMAP`](../../../ROADMAP.md) e a fila desta rodada ([`EXECUTION_STATE.md`](EXECUTION_STATE.md)) tem uma linha aqui. Nenhuma linha foi apagada. Quando a v0.14 não tocou num item, o estado é o da versão anterior, e a linha diz qual. Documentação, schema, stub ou teste isolado não contam como entrega.

Estados: `PASS`, `TESTED_LOCAL` (implementado e testado nesta máquina; CI final pendente na data da linha), `MEASURED_SMALL` (medido em amostra pequena, sem afirmação de superioridade), `PARTIAL`, `NOT_ADOPTED` (medido e recusado), `BLOCKED` (depende de decisão, pessoas ou plataforma; diz de quê), `NOT_RUN`, `DEFERRED` (com destino), `ACCEPTED_RISK`, `N/A`.

## Gates da 1.0 (ROADMAP)

| Gate | Estado na v0.14 | Evidência | O que falta (verificável) |
|---|---|---|---|
| 1 fidelidade separada de naturalidade | PARTIAL | R9 nos quatro corpora sem regressão e com +2 omissões pegas (A2); juiz qualificado da 0.13; C1 sem crítico no par entregue | holdout independente e revisão humana cega (C2) |
| 2 consistência de voz | PARTIAL | voz por contexto, conflito não forçado (`b4f177e`) | corpus consentido de autor e avaliação humana |
| 3 regionalidade | PARTIAL | atlas com ALiB verificado, abstenção e ambiguidade; agente usa o atlas pelo `regional check` (`b2a6a29`, reexecução L04) | revisão por falantes; cobertura além de um referente e do Centro-Sul |
| 4 falsos positivos | PARTIAL | R9: 1629/1632, 557/557, 595/598, 644/644 | regiões fora do corpus; holdout independente |
| 5 proveniência/licença | ACCEPTED_RISK (Q05) | [`Q05_AUDIT.md`](Q05_AUDIT.md): árvore e tags novas limpas; opção 1, decisão do mantenedor em 21/12/2026 | a primeira estável limpa passa a ser a Latest |
| 6 regressões bloqueiam release | PARTIAL → PASS na CI final | suíte completa local; Assertiva achou uma regressão que a suíte focal não pegou, corrigida antes do merge | CI manual final verde na candidata |
| 7 detector fora do objetivo | PASS (herdado, Q09) | nenhum detector no produto; SKILL proíbe | — |
| 8 skill-only × system-level | MEASURED_SMALL | C1: 18 sessões, 3 braços | campanha maior com juiz cego de outro fornecedor |
| 9 adapter/modelo especializado | N/A (não adotado) | — | só com ganho defensável; não é requisito da 1.0 |

## Fila da v0.14

As 22 linhas (A1–A8, B1–B9, C1–C2, D1, E1–E2), com estado, evidência e commit, estão em [`EXECUTION_STATE.md`](EXECUTION_STATE.md). Resumo: TESTED_LOCAL A1, A2, A4, B1, B2, B5, B6 (capacidade), B7, B8; IMPLEMENTED/DONE A3, A5, B3; MEASURED_SMALL A6, C1; PARTIAL B9; DONE D1, E1; ACCEPTED_RISK A8 (Q05, opção 1); BLOCKED B4 (medição), C2 (pessoas); DEFERRED A7 (v0.15: conjunto de conferência novo, congelado antes do teste).

## Pacotes da v0.12 (VN12, VN-E, VN-L, VO) e gaps herdados

| ID | Promessa | Estado v0.12 → 0.13 | Estado v0.14 | Implementação / evidência / commit |
|---|---|---|---|---|
| VN12-01 | reconciliação | PASS | PASS (herdado) | — |
| VN12-02 | qualidade editorial | PARTIAL | PARTIAL | sem humano; C1 descritivo |
| VN12-03 | leitura native-first | PASS | PASS (herdado) | — |
| VN12-04 | DOCX seguro | PASS | PASS (herdado) | — |
| VN12-05 | qualificação e UX | PARTIAL | PARTIAL | instalação limpa do wheel (B9); `rubric` sem arquivo e `standards show` vindos da C1 (`8228e44`, `203981f`) |
| VN12-06 | templates e ciência | DEFERRED → PARTIAL (I-06) | TESTED_LOCAL | segundo template, descoberta por configuração, `requires_authority`, `discovery` (`309aa4b`, `8f8da2e`); agente audita pelo registro (reexecução L05) |
| VN12-07 | voz autoral (Q07) | DEFERRED → NOT_ADOPTED v3 | TESTED_LOCAL (capacidade); qualidade PARTIAL | `b4f177e` |
| VN12-08 | Observatory | DEFERRED → DONE (I-05) | TESTED_LOCAL | Context Studio, QA 87/87 (`969280a`) |
| E01 | reconciliar #4 | PASS | PASS (herdado) | — |
| E02 | avaliação semântica independente | PARTIAL | PARTIAL | juiz Codex qualificado na 0.13; sem juiz cego na C1 (Codex encerrado pelo mantenedor) |
| E03 | meta-avaliação e mutação | PARTIAL | PARTIAL | harness do juiz com instrumento e hash por par (`2cee7e9`) |
| E04 | contexto aberto | PARTIAL (GAP-18 aceito) | PARTIAL | gêneros abertos por semelhança (`58da9ec`) |
| E05 | documentos nativos | rodada | PASS (herdado) | — |
| E06 | identidade e ativação | PARTIAL | PARTIAL | Claude Code medido na C1; Skill passou a disparar para normas do destino (`b2a6a29`); Codex/Gemini `NOT_RUN` |
| E07 | metamórfico/diferencial | rodada | PASS | R9 em cada mudança do `compare` desta rodada (`v014-a2b`, `v014-b2`, `v014-a2c`, selados) |
| E08 | durabilidade/custo | PASS herdado | PASS | política de evidência e selo (`1e70bbb`) |
| E09 | governança de corpus | PARTIAL | PARTIAL | Q05 `ACCEPTED_RISK` (opção 1); corpus privado continua fora do repositório |
| E10 | ecossistema | DEFERRED | PASS (rodada) | dogfood Engine e Assertiva nesta rodada, com dois achados reais corrigidos (D1) |
| L01, L35 | reconciliação e documentação | rodada | PASS | índice e trace da 0.13 reconciliados (`a1680f5`) |
| L02 | Skill agent-led | PARTIAL | PARTIAL | C1; regra regional reconciliada; caminho de normas |
| L03 | engine sem chave/rede | PASS | PASS | `doctor` no venv limpo |
| L04 | TaskContext aberto | PARTIAL | PARTIAL | gêneros abertos; `--attr` livre (herdado) |
| L05, L06, L09 | ortografia, gramática, diagnóstico | PARTIAL | PARTIAL | A7 DEFERRED (v0.15); sinal de grafia de época no `compare` (`ec84947`) |
| L07, L21 | semântica, proteção científica | PARTIAL | PARTIAL | omissão alinhada (`763609a`); hedge: I-06 |
| L08 | literatura | PARTIAL | PARTIAL | R9 literário 595/598 |
| L10, L11 | NO_CHANGE, orçamento de correções | PARTIAL | MEASURED_SMALL | C1: L01 e L04 sem mudança nas duas Skills |
| L12–L15 | atlas, dialeto, história, oralidade | DEFERRED → PARTIAL (I-08) | TESTED_LOCAL (atlas, épocas); oralidade PARTIAL | `68c9cb9`, `ec84947`, `b2a6a29` |
| L16 | Knowledge Watcher | PASS herdado | PASS | confiança por fonte (`eff2d64`) |
| L17–L19 | corpus privado, ingestão, splits | PARTIAL | PARTIAL | sem corpus privado usado (regra) |
| L20 | Voice Profile | DEFERRED → NOT_ADOPTED v3 | TESTED_LOCAL (capacidade) | `b4f177e` |
| L22 | citações, fórmulas, estrutura | rodada | PASS (herdado) | ano com letra corrigido na 0.13 |
| L23 | templates e normas | DEFERRED | TESTED_LOCAL | B5 |
| L24, L25 | layout, documento longo | rodada | PASS (herdado) | — |
| L26 | proveniência | PASS herdado | PASS | — |
| L27, L28 | baselines, juízo humano | PARTIAL | PARTIAL | baseline sem Skill na C1; juízo humano `BLOCKED` (pessoas) |
| L29 | detectores isolados | PASS | PASS | — |
| L30 | pesquisa e licenças | rodada | PASS | fontes do atlas, leis de ortografia e Alfa verificadas na fonte primária |
| L31 | Observatory/Studio | DEFERRED | TESTED_LOCAL | `969280a` |
| L32 | dogfood recíproco | DEFERRED → EXECUTED | DONE | D1: Engine e Assertiva sobre a candidata; VozNativa sobre a Assertiva na 0.13 (PR #25) |
| L33 | UX e compatibilidade | rodada | PARTIAL | B9 |
| L34 | segurança, regressão, performance | rodada | PASS | conteúdo hostil recusado no conhecimento (`eff2d64`); suíte completa |
| VO-01 | autoridade dos sinais | PARTIAL | PARTIAL | sinais novos são info (grafia) |
| VO-02 | auditoria de testes e dados | PASS herdado | PASS | Assertiva executou a suíte |
| VO-03 | contexto, voz, regional, templates | DEFERRED | TESTED_LOCAL | B1–B6 |
| VO-04 | Skill e qualidade editorial | PARTIAL | MEASURED_SMALL | C1 |
| VO-05 | privacidade, documentos, integração | rodada | PASS | privacy gate em cada push |
| V011-GAP-36 | substituição no lugar | FIXED | FIXED (herdado) | — |
| V011-GAP-34 | condensação | OPEN → INCONCLUSIVE | BLOCKED (medição) | B4 |
| V011-GAP-14, 26 | lista ampliada; entidade derivada | OPEN por decisão; I-21 PROPOSED | OPEN por decisão | sem regra lexical nova (arquitetura agent-led) |
| V105-GAP-23 | NO_CHANGE no braço sem juiz | OPEN → EXPLAINED | EXPLAINED (herdado) | — |
| V105-GAP-18 | gênero `unknown` | ACCEPTED_RISK | ACCEPTED_RISK | I-20 NOT_ADOPTED |
| privacy_gate com localização | backlog `0259dab` | DEFERRED | conflito com o gate da v0.11; o gate atual já aponta arquivo e linha sem ecoar valor |
| Replay das 277 saídas da v0.11 | arquivos fora da máquina | BLOCKED | arquivos perdidos; não há o que reexecutar |

## Itens da 0.13 (I-01 a I-22)

| ID | Estado 0.13 | Estado v0.14 | Nota |
|---|---|---|---|
| I-01 | DONE | DONE | — |
| I-02 | DONE (juiz) | DONE | — |
| I-03 | DONE | DONE; harness endurecido (A1) | `2cee7e9` |
| I-04 | INCONCLUSIVE | BLOCKED (medição) | B4 |
| I-05 | DONE | DONE + Context Studio | `969280a` |
| I-06 | PARTIAL | PARTIAL | template e normas TESTED_LOCAL; hedge reescrito continua bloqueado pelo gate (A7) |
| I-07 | PARTIAL | PARTIAL | corpora sem mudança |
| I-08 | PARTIAL | TESTED_LOCAL (atlas e épocas) | B1, B2 |
| I-09 | NOT_ADOPTED v3 | capacidade por contexto TESTED_LOCAL | B6 |
| I-10 | PARTIAL | PARTIAL | B9 |
| I-11 | BLOCKED (juiz cego) | MEASURED_SMALL (sem juiz cego) | C1 |
| I-12 | PARTIAL | DONE (D1) | Engine e Assertiva rodaram na candidata; achados corrigidos |
| I-13 | DONE (0.13) | E2 desta rodada | — |
| I-14 | BLOCKED | BLOCKED | Q05 resolvido (`ACCEPTED_RISK`); revisão humana cega e holdout independente dependem de pessoas |
| I-15 | DONE | DONE; fala omitida em diálogo corrigida (A2) | `763609a` |
| I-16 | DONE (medido) | MEASURED_SMALL (A6) | — |
| I-17 | NOT_ADOPTED | NOT_ADOPTED | o hook não volta |
| I-18 | DONE | DONE | — |
| I-19 | DONE | DONE | — |
| I-20 | NOT_ADOPTED | NOT_ADOPTED | — |
| I-21 | PROPOSED | PROPOSED | entidade derivada em condensação: sem conjunto medido, sem regra nova |
| I-22 | BLOCKED | BLOCKED | Codex encerrado pelo mantenedor; Gemini ausente |

## Decisões que ficam com o mantenedor ou com pessoas

1. **Q05** (gate 5): resolvido, opção 1 (risco do histórico aceito), decisão do mantenedor em 21/12/2026.
2. **Revisão humana cega e holdout independente** (gates 1–3): o pacote está em C2; a execução depende de pessoas.
3. **Juiz cego de outro fornecedor na campanha** (gate 8): depende de liberar o Codex ou outro host.

# Rastreabilidade cumulativa (rodada integral)

> **Registro histórico da 0.13.0rc1** (integrada em `main` pela PR #9, tag `v0.13.0rc1`). O estado atual por ID está na rodada v0.14 ([`../v0.14/EXECUTION_STATE.md`](../v0.14/EXECUTION_STATE.md)). Leitura desta tabela: quando um tema aparece em duas linhas, a de baixo é a mais recente (por exemplo, "ordem temporal e conteúdo trocado" abriu como OPEN e foi coberto pelo juiz qualificado, QUALIFIED, na linha seguinte); as linhas "sem mudança" do fim refletem o fechamento da rodada, não a v0.14.
>
> Texto original do cabeçalho: estado por ID, na candidata `evolution/integral-voznativa-v1`. Linhas sem mudança nesta rodada apontam para a matriz da v0.12 ([`../v0.12/TRACEABILITY.md`](../v0.12/TRACEABILITY.md)), que continua sendo o registro dos estados daquela versão; nenhuma linha antiga é apagada. Estados: PASS, PARTIAL, FAIL, NOT_RUN, BLOCKED, DEFERRED, REJECTED, N/A, OPEN, FIXED.

## Origens (PRs e branches)

| Origem | Disposição | SHA | Evidência |
|---|---|---|---|
| PR #7 0.12.0rc1 | INTEGRATED (base) | `6641330` | [`PLAN.md`](PLAN.md) |
| PR #8 metodologia | INTEGRATED (merge, reconciliação semântica da seção 3) | `7c7f6d7` → `16a1d69` | METHODOLOGY seções 7–8 |
| `docs/adaptive-assurance-research-20261207` | EQUIVALENT (cherry-pick `-x` em `c76c2d6`) | `23e12f3` | diff vazio do arquivo |
| 16 branches históricas | N/A (ancestrais da `main`) | — | `git rev-list --left-right --count` |
| `dev/v0.10.5` local (3 commits) | decidido no CP0 da v0.12; não repetido | `038a2ba`, `0259dab`, `869f0c7` | [`../v0.12/PLAN.md`](../v0.12/PLAN.md) |

## Hipóteses da PR #8

| ID | Estado | Evidência | Próxima ação |
|---|---|---|---|
| VN-A falso bloqueio antes do juiz | MANTIDO (inventário; nenhum falso bloqueio `critical` reproduzido em texto real) | [`AUDIT.md`](AUDIT.md) | reabrir com falso bloqueio reproduzido |
| VN-B seleção lexicográfica | FIXED (`85e4a0e`) | `evals/test_v013_candidate_selection.py`; mutação 2/2 | — |
| VN-C juiz que inventaria só o fácil | FIXED (`8f26c90`); juiz real não afetado nos pares de desenvolvimento | `evals/test_v013_judge_inventory.py`; sonda live 24 chamadas; mutação 4/4 | medir em conjunto prospectivo com juiz de outro fornecedor |

## Itens da missão tratados nesta janela

| ID | Estado | Evidência | Destino |
|---|---|---|---|
| CP3 leitura de cabeçalho/rodapé/notas/comentários | IMPLEMENTED, TESTED_LOCAL (`0eec64e`) | `evals/test_v013_docx_other_parts.py`; documento escrito pelo Word (v0.12) | edição dessas partes: não suportada |
| V105-GAP-23 (comportamento) | EXPLAINED: braço B5 sem juiz; 8/9 `edit_required` entregaram candidata | [`AUDIT.md`](AUDIT.md) | — |
| Ledger: ordem temporal e conteúdo trocado sem sinal | OPEN (novo; "Depois"→"Antes", "preço"→"prazo") | [`AUDIT.md`](AUDIT.md) | backlog P1 (CP2.4) |
| Evidência bruta da v0.12 em pasta temporária | FIXED (copiada para fora da pasta temporária); a cópia foi removida na limpeza de disco de 19/12/2026 | `../v012-integral-evidence/v012-round-raw/` (removida) | só os agregados nos documentos da v0.12 |
| Gate 4 (falsos positivos): replay R9 | PASS sem regressão: 1.625/1.632, 1 falso alarme, 1 `ERROR_CONFIRMED` | [`AUDIT.md`](AUDIT.md) | falsos negativos restantes (6) seguem limite |
| Não determinismo por `PYTHONHASHSEED` em `compare` | FIXED (`13f852b`) | `evals/test_v013_hashseed_determinism.py`; campanha sob 2 sementes idêntica | — |
| Oráculo de seleção aceitava paráfrase não equivalente | FIXED (`d9e09fa`) | `evals/test_v013_candidate_selection.py` | testes v0.11 congelados mantidos (protocolo, não equivalência) |
| VN-B: NO_CHANGE ao lado de edição; texto rejeitado rejulgado; candidata retida | FIXED (`d9e09fa`) | idem; vermelho no código anterior | seleção por qualidade editorial: não adotada (custo sem necessidade) |
| VN-C: citação inventada da candidata | FIXED (`c3450e3`) | `evals/test_v013_judge_inventory.py` | leitura errada com citação real: só medida no juiz (I-03) |
| DOCX `text_complete` com texto não lido (prefixo, UTF-16, nome de parte, gráfico/DrawingML); controle vinculado a dados | FIXED (`ebd25f5`) | `evals/test_v013_docx_coverage_honesty.py` | texto oculto extraído como normal |
| Ordem temporal e conteúdo trocado sem sinal no gate | QUALIFIED (`3ca3c1d`): haiku e Codex, 0/44 falso aceite cada | `scripts/v013_judge_qualification.py`, `evals/v013/judge_pairs.json` | pares de desenvolvimento, não holdout |
| Juiz de outro fornecedor (I-03) | QUALIFIED: Codex 0/44 falso aceite, 31/34 legítimas aceitas | [`AUDIT.md`](AUDIT.md) | `vnc1-L1` rótulo discutível (alcance da exceção) |
| Texto técnico/científico na fidelidade (CP4) | PARTIAL: 0/26 violações aceitas; unidade por extenso FIXED; hedge reescrito bloqueado pelo gate | `evals/v013/judge_pairs_technical.json`; `evals/test_numerals.py::MeasureNames` | hedge: regra VN-A exige texto real; normas ABNT só "prováveis" (`docs/research/RESEARCH_LOG.md`) |
| Corpus literário de um só autor (CP5) | IMPROVED (`5686568`): 8 autores novos, 12 obras, `ACCESS_VERIFIED`; R9 nelas 593/598 | `evals/v013/LITERARY_MANIFEST.json`; [`AUDIT.md`](AUDIT.md) | autores contemporâneos, outros gêneros e regiões; o conjunto virou desenvolvimento |
| Negação retirada de outra oração passava como info | FIXED (`7dcaa67`): R9 1.625 → 1.627 sem falso alarme novo | `evals/test_v0105_real_text_gaps.py` | 4 faltas restantes no R9 |
| Texto de época/literário editado pela norma de hoje sem pedido (CP6) | FIXED (`3109ca3`): planos `edit` no R9 17 → 13, só os do Machado | `evals/test_planner.py::PeriodAndLiteraryMaterial` | `plural_agreement` falso em sintaxe literária: nota, mantido (limite) |
| Dogfood recíproco (CP10) | EXECUTED: Engine `CLI_EXECUTED_STATIC`, Assertiva `AUDIT_EXECUTED`, Framework `REAL_HOST_EXECUTED`, VozNativa → Assertiva `CLI_EXECUTED` | [`DOGFOOD.md`](DOGFOOD.md) | issues Assertiva #21–#23, Engine #11–#12 |
| Fila da v0.13 fora de `EVIDENCE_PATHS` (achado do Engine e do Framework) | FIXED | `evals/test_v012_ci_evidence_paths.py`; vermelho antes | registrar antes da CI final (I-13) |
| Juiz em texto real (I-15) | MEASURED: haiku 2/61 falso aceite (IC 0,9–11,2%), Codex parcial 0/14 | [`AUDIT.md`](AUDIT.md); `scripts/experiments/v013_real_text_judge.py` | amostra sem textos longos e sem `local_only` |
| Entregas da Skill sem `compare` (I-16) | MEASURED: 35/53 sem `compare`; mecanismo no host PROPOSED (I-17) | [`AUDIT.md`](AUDIT.md) | A/B ao vivo antes de adotar |
| Hook no host que exige `compare` (I-17) | NOT_ADOPTED: dano 0 nos dois braços, atrito em reduções pedidas | [`AUDIT.md`](AUDIT.md); `scripts/experiments/v013_compare_hook_ab.py` | sem juízo de qualidade; só haiku |
| Skill instalada (jornada do agente) | FIXED: 7 referências quebradas na cópia instalada; teste numa instalação real | `evals/test_installed_skill.py`; [`DOGFOOD.md`](DOGFOOD.md) | — |
| Jornalismo contemporâneo (I-07) | MEASURED: 120 notícias CC BY 4.0, R9 557/557 com o código congelado; falso positivo de palavra repetida diante de nome próprio FIXED | [`AUDIT.md`](AUDIT.md); `scripts/v013_build_news_corpus.py`; `evals/v013/NEWS_MANIFEST.json` | itens não conferidos um a um: só processamento local |
| Erros gramaticais injetados (I-18) | IMPROVED: falsos alarmes de `plural_agreement` em texto publicado 90 → 30, 6 → 5, 11 → 2; recall igual na conferência (desvio da regra congelada registrado) | [`AUDIT.md`](AUDIT.md); `scripts/experiments/v013_injected_errors.py`; `evals/test_v010_plural_real_text.py` | verbo após clítico; "nós" fora da lista fechada |
| Roteador em jornalismo (I-20) | NOT_ADOPTED: com `news` declarado, 0 planos mudam em 97 notícias `unknown`; 3 diagnósticos leves a mais | [`AUDIT.md`](AUDIT.md) | reabrir se o planner depender do gênero |
| Hedge retirado em texto científico real (I-06, VN-A) | MEASURED: 100/100 discussões, 159/160 nos 427 textos, por `modality_changed` | [`AUDIT.md`](AUDIT.md); `scripts/experiments/v013_hedge_removal.py` | só três padrões; edições do planner em discussões sem juízo |
| Ano de citação com letra ("1992a") trocado passava | FIXED: R9 discussões 643 → 644/644, demais corpora idênticos | `evals/test_numerals.py::CitationYearWithLetter`; `scripts/v013_build_science_corpus.py` | — |
| Voice Profile v3 (CP7) | NOT_ADOPTED: drift mede gênero mais que autor; v2 mantido | `scripts/experiments/v013_drift_calibration.py` | autor consentido; perfil por gênero/canal |
| V011-GAP-34 condensação no redator | INCONCLUSIVE (juiz 5/8 âncoras fiéis limpas < 6/8); produto inalterado | [`AUDIT.md`](AUDIT.md), [`PLAN.md`](PLAN.md) | fatos atômicos e âncoras auditadas antes de congelar |

## Pacotes VN12, VN-E, VN-L/T, VO, gaps herdados

Sem mudança, salvo as linhas acima: estados e destinos da matriz da v0.12. VN12-06 (templates), VN12-07 (voz), VN12-08 (Observatory), CP5 (corpus novo), CP6 (regional), CP10 (campanha live ampla) continuam DEFERRED com destino; dependem de orçamento de campanha, material consentido ou pessoas.

## Gates da 1.0 (ROADMAP)

| Gate | Estado atual | Falta |
|---|---|---|
| 1 fidelidade separada de naturalidade | PARTIAL | holdout independente, revisão humana |
| 2 consistência de voz | NOT_RUN | corpus consentido, avaliação humana |
| 3 regionalidade | NOT_RUN | evidência revisada, falantes |
| 4 falsos positivos | PARTIAL | R9 sem regressão na candidata (`13f852b`); corpora novos de literatura (593/598) e jornalismo (557/557, 1 falso positivo corrigido); faltam divulgação científica e regiões (CP5) |
| 5 proveniência/licença | PARTIAL | Q05 (mantenedor) |
| 6 regressões bloqueiam release | PARTIAL | qualificação e CI final na candidata |
| 7 detector fora do objetivo | PASS (Q09) | reexecutar na candidata |
| 8 skill-only × system-level | PARTIAL (Q03) | nenhum sistema externo executado |
| 9 adapter/modelo especializado | N/A | não adotado |

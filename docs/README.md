# Documentação do VozNativa

Comece pelo [`README`](../README.md) do projeto. Esta página leva cada pessoa ao documento certo; o estado de cada documento (vigente, histórico, de execução) está no [inventário](releases/v0.8/DOCS_INVENTORY.md); as pastas e os caminhos antigos, no [mapa de caminhos](PATH_MAP.md).

## Começar

| Quero... | Documento |
|---|---|
| instalar no Windows, Linux ou macOS | [guide/INSTALL.md](guide/INSTALL.md) |
| ver funcionando sem modelo nem chave (`doctor`, `demo`) | [guide/QUICKSTART.md](guide/QUICKSTART.md#1-ver-funcionando) |
| conferir se uma reescrita mudou o sentido | [guide/QUICKSTART.md](guide/QUICKSTART.md#2-conferir-uma-reescrita) |
| entender `NO_CHANGE`, `needs_judgment`, `returned_original` | [guide/QUICKSTART.md](guide/QUICKSTART.md#4-desfechos-do-rewrite) |
| revisar um Word (.docx) ou extrair um PDF | [v0.9/DOCUMENTS.md](releases/v0.9/DOCUMENTS.md) |
| reescrever com um modelo (agente ou servidor local) | [guide/PROVIDERS.md](guide/PROVIDERS.md) |
| revisar um documento longo | [guide/QUICKSTART.md](guide/QUICKSTART.md#6-documento-longo-normas-e-avaliação) |
| usar como Agent Skill (Claude Code, Codex, Gemini CLI) | [guide/AGENT_SKILL.md](guide/AGENT_SKILL.md) e [`SKILL.md`](../SKILL.md) |
| criar ou validar um pack de comunidade | [guide/PACKS.md](guide/PACKS.md) e [policy/CONTRIBUTING_LINGUISTIC_DATA.md](policy/CONTRIBUTING_LINGUISTIC_DATA.md) |
| consultar todos os comandos e opções | [guide/CLI.md](guide/CLI.md) (gerado do `--help`) |
| resolver um erro | [guide/TROUBLESHOOTING.md](guide/TROUBLESHOOTING.md) |
| saber o que é seguro, privado e licenciado | [LICENSING.md](policy/LICENSING.md); seção "Limites" do [README](../README.md) |

## Entender e integrar (desenvolvedores)

| Documento | Conteúdo | Estado |
|---|---|---|
| [v08/ARCHITECTURE.md](releases/v0.8/ARCHITECTURE.md) | os três modos (determinístico, assistido por modelo, conduzido por agente), componentes, contratos, fronteiras de confiança | vigente |
| [guide/CLI.md](guide/CLI.md) | referência da CLI | vigente, gerado |
| [v08/SEMANTICS.md](releases/v0.8/SEMANTICS.md) | quadros de evento, destinatário, conversos; causas dos erros restantes | vigente |
| [v08/DOCUMENT_STANDARDS.md](releases/v0.8/DOCUMENT_STANDARDS.md) | normas, editais, rubricas: o que existe e com que fontes | vigente |
| [REGIONAL_EVIDENCE.md](evidence/REGIONAL_EVIDENCE.md) | Regional Evidence Packs e abstenção | vigente (desde a v0.5) |
| [CORPUS_AND_EVIDENCE_STRATEGY.md](evidence/CORPUS_AND_EVIDENCE_STRATEGY.md) | corpora e níveis de evidência | vigente |
| [V07_LINGUISTICS.md](releases/v0.7/V07_LINGUISTICS.md), [V07_INTEGRITY_AND_PROVENANCE.md](releases/v0.7/V07_INTEGRITY_AND_PROVENANCE.md) | análise verbal e diagnóstico; integridade e proveniência | vigentes (desde a v0.7) |
| [adr/](architecture/adr/) ([0001](architecture/adr/ADR-0001-regional-evidence-packs.md), [0002](architecture/adr/ADR-0002-linguistic-analysis.md), [0003](architecture/adr/ADR-0003-standards-registry.md)) | decisões de arquitetura | vigentes |
| [MODEL_ADAPTER_TRACK.md](architecture/MODEL_ADAPTER_TRACK.md) | trilha opcional de modelos e adapters | plano futuro |
| [DESIGN_SPEC.md](architecture/DESIGN_SPEC.md), [ARCHITECTURE_AND_RESEARCH.md](architecture/ARCHITECTURE_AND_RESEARCH.md) | tese de produto e arquitetura das primeiras versões | históricos; a arquitetura vigente é a da v0.8 |

## Avaliação e evidência (pesquisadores)

| Documento | Conteúdo | Estado |
|---|---|---|
| [v08/EVAL_PROTOCOL.md](releases/v0.8/EVAL_PROTOCOL.md), [v08/EVAL_MATRIX.md](releases/v0.8/EVAL_MATRIX.md) | protocolo (`voznativa evaluate`, splits, replay) e matriz de eixos | vigentes |
| [v08/INDEPENDENCE_AND_LEAKAGE.md](releases/v0.8/INDEPENDENCE_AND_LEAKAGE.md) | o que um registro prova; vazamento encontrado entre conjuntos | vigente |
| [v08/PERFORMANCE.md](releases/v0.8/PERFORMANCE.md) | curvas de tempo e memória | vigente |
| [v08/REAL_RUNS.md](releases/v0.8/REAL_RUNS.md) | execuções com provider e agente reais: cenários, consumo, autorização | vigente (NOT_RUN) |
| [v08/THREAT_MODEL.md](releases/v0.8/THREAT_MODEL.md) | fronteiras, ameaças, controle e prova por ameaça, risco residual | vigente |
| [v0.8.1/RELEASE_NOTES.md](releases/v0.8.1/RELEASE_NOTES.md) | notas da release 0.8.1 (inglês): correções, evidências, qualificação, limitações, instalação | release 0.8.1 |
| [v0.8.1/RELEASE_QUALIFICATION.md](releases/v0.8.1/RELEASE_QUALIFICATION.md) | qualificação da 0.8.1: critérios fixados antes, resultados, CI, decisão estável × pre-release | registro da v0.8.1 |
| [v08/DOGFOOD_TCC2.md](releases/v0.8/DOGFOOD_TCC2.md) | segundo dogfood: documento acadêmico só em PDF, DF-06 a DF-09, replay antes × depois | registro da v0.8.1 (branch) |
| [v08/DOGFOOD_TG1.md](releases/v0.8/DOGFOOD_TG1.md) | dogfood agent-led com documento acadêmico longo e provider real: DF-01 a DF-04, replay antes × depois | registro da v0.8.1 (branch) |
| [v08/ASSERTIVA_AGENT_AUDIT.md](releases/v0.8/ASSERTIVA_AGENT_AUDIT.md) | dogfood da Assertiva: falsos verdes confirmados por controle negativo, mutação, patches para upstream | registro do CP14 |
| [v08/DERIVANTA_AGENT_AUDIT.md](releases/v0.8/DERIVANTA_AGENT_AUDIT.md) | dogfood do Derivanta: inspeção, rastreabilidade, retestes, defeito corrigido no Engine | registro do CP15 |
| [v08/RELEASE_QUALIFICATION.md](releases/v0.8/RELEASE_QUALIFICATION.md) | qualificação da 0.8.0.dev0: plataformas, CI, auditorias no código final, externos | registro do CP16–CP18 |
| [v0.12/PLAN.md](releases/v0.12/PLAN.md), [v0.12/TRACEABILITY.md](releases/v0.12/TRACEABILITY.md), [v0.12/QUALIFICATION.md](releases/v0.12/QUALIFICATION.md), [v0.12/RESEARCH.md](releases/v0.12/RESEARCH.md) | plano, rastreabilidade, qualificação (Q01–Q13, D1–D6) e pesquisa da 0.12.0rc1 | vigente (release candidate) |
| [v0.13/PLAN.md](releases/v0.13/PLAN.md), [v0.13/EXECUTION_STATE.md](releases/v0.13/EXECUTION_STATE.md), [v0.13/AUDIT.md](releases/v0.13/AUDIT.md), [v0.13/TRACEABILITY.md](releases/v0.13/TRACEABILITY.md), [v0.13/DOGFOOD.md](releases/v0.13/DOGFOOD.md) | plano, fila, auditoria, rastreabilidade e dogfood recíproco da rodada integral | registro da 0.13.0rc1 (tag `v0.13.0rc1`, pre-release; PR #9 e #10 integradas) |
| [v0.15/EXECUTION_STATE.md](releases/v0.15/EXECUTION_STATE.md), [v0.15/AUDIT.md](releases/v0.15/AUDIT.md), [v0.15/PLAN_F1_F2.md](releases/v0.15/PLAN_F1_F2.md), [v0.15/PROMISE_MATRIX.md](releases/v0.15/PROMISE_MATRIX.md) | fila, auditoria e plano congelado da v0.15 (conferência nova do diagnóstico, cautela reescrita, atlas nas capitais) |
| [v0.16/EXECUTION_STATE.md](releases/v0.16/EXECUTION_STATE.md), [v0.16/AUDIT.md](releases/v0.16/AUDIT.md), [v0.16/PLAN.md](releases/v0.16/PLAN.md), [v0.16/PROMISE_MATRIX.md](releases/v0.16/PROMISE_MATRIX.md) | fila, auditoria e plano congelado da v0.16 (precisão do diagnóstico, gênero acadêmico, motivos do planner, terceiro conjunto) |
| [v0.17/EXECUTION_STATE.md](releases/v0.17/EXECUTION_STATE.md), [v0.17/AUDIT.md](releases/v0.17/AUDIT.md), [v0.17/PLAN.md](releases/v0.17/PLAN.md), [v0.17/PROMISE_MATRIX.md](releases/v0.17/PROMISE_MATRIX.md) | fila, auditoria e plano congelado da v0.17 (clítico, termo estrangeiro composto, sigla, cadeia nominal, quarto conjunto) |
| [v0.18/EXECUTION_STATE.md](releases/v0.18/EXECUTION_STATE.md), [v0.18/AUDIT.md](releases/v0.18/AUDIT.md), [v0.18/PLAN.md](releases/v0.18/PLAN.md), [v0.18/PROMISE_MATRIX.md](releases/v0.18/PROMISE_MATRIX.md) | fila, auditoria e plano congelado da v0.18 (sigla em maiúsculas, advérbio depois de determinante, tríade, quinto conjunto) |
| [v0.19/EXECUTION_STATE.md](releases/v0.19/EXECUTION_STATE.md), [v0.19/AUDIT.md](releases/v0.19/AUDIT.md), [v0.19/PLAN.md](releases/v0.19/PLAN.md), [v0.19/PROMISE_MATRIX.md](releases/v0.19/PROMISE_MATRIX.md) | fila, auditoria e plano congelado da v0.19 (clítico antes de -em, composto inglês, advérbio de tempo, repetição em série, sexto conjunto) |
| [v0.20/EXECUTION_STATE.md](releases/v0.20/EXECUTION_STATE.md), [v0.20/AUDIT.md](releases/v0.20/AUDIT.md), [v0.20/PLAN.md](releases/v0.20/PLAN.md), [v0.20/PROMISE_MATRIX.md](releases/v0.20/PROMISE_MATRIX.md) | fila, auditoria e plano congelado da v0.20 (consolidação: atlas e período, gênero explícito, estrato histórico, teste ao vivo, sétimo conjunto) |
| [v0.21/EXECUTION_STATE.md](releases/v0.21/EXECUTION_STATE.md), [v0.21/AUDIT.md](releases/v0.21/AUDIT.md), [v0.21/PLAN.md](releases/v0.21/PLAN.md), [v0.21/PROMISE_MATRIX.md](releases/v0.21/PROMISE_MATRIX.md) | fila, auditoria e plano congelado da v0.21 (clítico antes de -ifica/-iza, oitavo conjunto) |
| [v0.22/EXECUTION_STATE.md](releases/v0.22/EXECUTION_STATE.md), [v0.22/AUDIT.md](releases/v0.22/AUDIT.md), [v0.22/PLAN.md](releases/v0.22/PLAN.md), [v0.22/PLAN_CONSOLIDATION.md](releases/v0.22/PLAN_CONSOLIDATION.md), [v0.22/PROMISE_MATRIX.md](releases/v0.22/PROMISE_MATRIX.md) | fila, auditoria e planos da v0.22 (crase antes de adjetivo, clítico depois de "e", atlas de 1889, estrato de fala, fontes históricas, nono conjunto) |
| [v0.23/EXECUTION_STATE.md](releases/v0.23/EXECUTION_STATE.md), [v0.23/AUDIT.md](releases/v0.23/AUDIT.md), [v0.23/PLAN.md](releases/v0.23/PLAN.md), [v0.23/PROMISE_MATRIX.md](releases/v0.23/PROMISE_MATRIX.md) | fila, auditoria e plano congelado da v0.23 (nome científico, números colados por "x", nome divino e clítico, décimo conjunto) |
| [v0.24/EXECUTION_STATE.md](releases/v0.24/EXECUTION_STATE.md), [v0.24/AUDIT.md](releases/v0.24/AUDIT.md), [v0.24/PLAN.md](releases/v0.24/PLAN.md), [v0.24/PLAN_2.md](releases/v0.24/PLAN_2.md), [v0.24/PLAN_3.md](releases/v0.24/PLAN_3.md), [v0.24/PROMISE_MATRIX.md](releases/v0.24/PROMISE_MATRIX.md), [v0.24/HUMAN_REVIEW.md](releases/v0.24/HUMAN_REVIEW.md) | fila, auditoria e planos da v0.24 (crase, omissão nas pontas, redação de segredos, atlas de 1853 a 1928), primeira matriz de promessas cumulativa e pacote de revisão humana |
| [v0.25/EXECUTION_STATE.md](releases/v0.25/EXECUTION_STATE.md), [v0.25/AUDIT.md](releases/v0.25/AUDIT.md), [v0.25/PLAN.md](releases/v0.25/PLAN.md), [v0.25/PROMISE_MATRIX.md](releases/v0.25/PROMISE_MATRIX.md) | fila, auditoria e plano congelado da v0.25 (citação e trecho estrangeiro, décimo segundo conjunto) e matriz de promessas da rodada |
| [v0.26/EXECUTION_STATE.md](releases/v0.26/EXECUTION_STATE.md), [v0.26/AUDIT.md](releases/v0.26/AUDIT.md), [v0.26/PLAN.md](releases/v0.26/PLAN.md), [v0.26/PROMISE_MATRIX.md](releases/v0.26/PROMISE_MATRIX.md) | fila, auditoria e plano congelado da v0.26 (citação longa no `compare`, décimo terceiro conjunto) e matriz de promessas da rodada |
| [v0.27/EXECUTION_STATE.md](releases/v0.27/EXECUTION_STATE.md), [v0.27/AUDIT.md](releases/v0.27/AUDIT.md), [v0.27/PLAN.md](releases/v0.27/PLAN.md), [v0.27/PLAN_2.md](releases/v0.27/PLAN_2.md), [v0.27/PLAN_3.md](releases/v0.27/PLAN_3.md), [v0.27/PROMISE_MATRIX.md](releases/v0.27/PROMISE_MATRIX.md) | fila, auditoria, plano congelado e adendos da v0.27 (aspas misturadas, décimo quarto conjunto) e matriz de promessas da rodada |
| [v0.28/EXECUTION_STATE.md](releases/v0.28/EXECUTION_STATE.md), [v0.28/AUDIT.md](releases/v0.28/AUDIT.md), [v0.28/PLAN.md](releases/v0.28/PLAN.md), [v0.28/PLAN_2.md](releases/v0.28/PLAN_2.md), [v0.28/PLAN_3.md](releases/v0.28/PLAN_3.md) | fila, auditoria, plano congelado e adendos da v0.28 (citação entre parágrafos, reprovada; sem versão publicada) |
| [v0.29/EXECUTION_STATE.md](releases/v0.29/EXECUTION_STATE.md), [v0.29/AUDIT.md](releases/v0.29/AUDIT.md), [v0.29/PLAN.md](releases/v0.29/PLAN.md), [v0.29/PROMISE_MATRIX.md](releases/v0.29/PROMISE_MATRIX.md) | fila, auditoria, plano congelado da v0.29 (o PROOFREAD não corrige dentro do que pode ser citação entre parágrafos) e matriz de promessas da rodada |
| [v0.30/EXECUTION_STATE.md](releases/v0.30/EXECUTION_STATE.md), [v0.30/AUDIT.md](releases/v0.30/AUDIT.md), [v0.30/PLAN.md](releases/v0.30/PLAN.md) | fila, auditoria e plano congelado da v0.30 (palavra repetida que é do texto, reprovada; sem versão publicada) |
| [v0.31/EXECUTION_STATE.md](releases/v0.31/EXECUTION_STATE.md), [v0.31/AUDIT.md](releases/v0.31/AUDIT.md), [v0.31/PLAN.md](releases/v0.31/PLAN.md), [v0.31/PLAN_2.md](releases/v0.31/PLAN_2.md) | fila, auditoria e os dois planos congelados da v0.31 (o mesmo alvo, duas tentativas reprovadas; sem versão publicada) |
| [v0.32/EXECUTION_STATE.md](releases/v0.32/EXECUTION_STATE.md), [v0.32/AUDIT.md](releases/v0.32/AUDIT.md), [v0.32/PLAN.md](releases/v0.32/PLAN.md), [v0.32/PLAN_2.md](releases/v0.32/PLAN_2.md) | fila, auditoria e os dois planos congelados da v0.32 (plural certo de "fazer" e "haver", duas tentativas reprovadas; sem versão publicada) |
| [v0.33/EXECUTION_STATE.md](releases/v0.33/EXECUTION_STATE.md), [v0.33/AUDIT.md](releases/v0.33/AUDIT.md), [v0.33/PLAN.md](releases/v0.33/PLAN.md), [v0.33/PROMISE_MATRIX.md](releases/v0.33/PROMISE_MATRIX.md) | fila, auditoria, plano congelado da v0.33 (o plural certo de "fazer" e "haver" não passa ao singular; perto de grafia antiga, "haver" só é sugerido) e matriz de promessas da rodada |
| [v0.34/EXECUTION_STATE.md](releases/v0.34/EXECUTION_STATE.md), [v0.34/AUDIT.md](releases/v0.34/AUDIT.md), [v0.34/PLAN.md](releases/v0.34/PLAN.md) | fila, auditoria e plano congelado da v0.34 (avisos de "ter" por "haver" e de "para mim" antes de infinitivo, reprovada; sem versão publicada) |
| [v0.35/EXECUTION_STATE.md](releases/v0.35/EXECUTION_STATE.md), [v0.35/AUDIT.md](releases/v0.35/AUDIT.md), [v0.35/PLAN.md](releases/v0.35/PLAN.md), [v0.35/PLAN_2.md](releases/v0.35/PLAN_2.md), [v0.35/PROMISE_MATRIX.md](releases/v0.35/PROMISE_MATRIX.md) | fila, auditoria, planos congelados da v0.35 (palavra repetida só sugerida; aviso de "Tem" por "há" só com sinal claro; a página se publica sozinha) e matriz de promessas da rodada |
| [v0.36/EXECUTION_STATE.md](releases/v0.36/EXECUTION_STATE.md), [v0.36/AUDIT.md](releases/v0.36/AUDIT.md), [v0.36/PLAN.md](releases/v0.36/PLAN.md), [v0.36/PLAN_2.md](releases/v0.36/PLAN_2.md), [v0.36/PROMISE_MATRIX.md](releases/v0.36/PROMISE_MATRIX.md) | fila, auditoria, planos congelados da v0.36 (aviso de "para mim" antes de infinitivo só onde cabe "para eu") e matriz de promessas da rodada |
| [v0.37/EXECUTION_STATE.md](releases/v0.37/EXECUTION_STATE.md), [v0.37/AUDIT.md](releases/v0.37/AUDIT.md), [v0.37/PLAN.md](releases/v0.37/PLAN.md), [v0.37/PLAN_2.md](releases/v0.37/PLAN_2.md), [v0.37/PLAN_3.md](releases/v0.37/PLAN_3.md), [v0.37/PROMISE_MATRIX.md](releases/v0.37/PROMISE_MATRIX.md) | fila, auditoria, planos congelados da v0.37 (aviso de mudança de tempo verbal só quando a frase conta um acontecimento da mesma cena) e matriz de promessas da rodada |
| [v0.38/EXECUTION_STATE.md](releases/v0.38/EXECUTION_STATE.md), [v0.38/AUDIT.md](releases/v0.38/AUDIT.md), [v0.38/PLAN.md](releases/v0.38/PLAN.md), [v0.38/PLAN_2.md](releases/v0.38/PLAN_2.md) | fila, auditoria e planos congelados da v0.38 (aviso de concordância de plural, reprovada; sem versão publicada) | registro da rodada |
| [v0.39/EXECUTION_STATE.md](releases/v0.39/EXECUTION_STATE.md), [v0.39/AUDIT.md](releases/v0.39/AUDIT.md), [v0.39/PROMISE_MATRIX.md](releases/v0.39/PROMISE_MATRIX.md), [v0.39/PLAN.md](releases/v0.39/PLAN.md), [v0.39/PLAN_VALUES.md](releases/v0.39/PLAN_VALUES.md), [v0.39/PLAN_FAITHFUL.md](releases/v0.39/PLAN_FAITHFUL.md), [v0.39/PLAN_QUE.md](releases/v0.39/PLAN_QUE.md), [v0.39/PLAN_LIVE.md](releases/v0.39/PLAN_LIVE.md), [v0.39/BENCHMARK_PLAN.md](releases/v0.39/BENCHMARK_PLAN.md), [v0.39/BENCHMARK.md](releases/v0.39/BENCHMARK.md), [v0.39/SOURCES.md](releases/v0.39/SOURCES.md), [v0.39/HUMAN_REVIEW.md](releases/v0.39/HUMAN_REVIEW.md) | consolidação: fila, auditoria, **matriz de promessas vigente**, planos congelados com o resultado, comparação com o LanguageTool, fontes procuradas, pacote de revisão humana | 0.39.0rc1 (estado atual) |
| [v0.68/EXECUTION_STATE.md](releases/v0.68/EXECUTION_STATE.md), [v0.68/AUDIT.md](releases/v0.68/AUDIT.md), [v0.68/PROMISE_MATRIX.md](releases/v0.68/PROMISE_MATRIX.md), [v0.68/PLAN.md](releases/v0.68/PLAN.md) | palavras parecidas ("bom censo", "a medida que"), verbo e nome no número errado ("devem haver", "dois pão") passam a ser apontados: fila, auditoria, **matriz de promessas vigente** e plano congelado | registro da 0.68.0rc1 |
| [v0.66/EXECUTION_STATE.md](releases/v0.66/EXECUTION_STATE.md), [v0.66/AUDIT.md](releases/v0.66/AUDIT.md), [v0.66/PROMISE_MATRIX.md](releases/v0.66/PROMISE_MATRIX.md), [v0.66/PLAN.md](releases/v0.66/PLAN.md) | formas que os livros escolares corrigem ("se ele propor", "tinha chego", "cujo o autor", "das 8h as 18h") passam a ser apontadas: fila, auditoria, matriz da versão e plano congelado | registro da 0.66.0rc1 |
| [v0.65/EXECUTION_STATE.md](releases/v0.65/EXECUTION_STATE.md), [v0.65/AUDIT.md](releases/v0.65/AUDIT.md), [v0.65/PROMISE_MATRIX.md](releases/v0.65/PROMISE_MATRIX.md), [v0.65/PLAN.md](releases/v0.65/PLAN.md) | palavras trocadas por outras parecidas ("esta" por "está", "mais" por "mas") passam a ser apontadas: fila, auditoria, matriz da versão e plano congelado | registro da 0.65.0rc1 |
| [v0.64/EXECUTION_STATE.md](releases/v0.64/EXECUTION_STATE.md), [v0.64/AUDIT.md](releases/v0.64/AUDIT.md), [v0.64/PROMISE_MATRIX.md](releases/v0.64/PROMISE_MATRIX.md), [v0.64/PLAN.md](releases/v0.64/PLAN.md) | oito descuidos comuns de quem escreve trabalho acadêmico passam a ser apontados: fila, auditoria, matriz da versão e plano congelado | registro da 0.64.0rc1 |
| [v0.63/EXECUTION_STATE.md](releases/v0.63/EXECUTION_STATE.md), [v0.63/AUDIT.md](releases/v0.63/AUDIT.md), [v0.63/PROMISE_MATRIX.md](releases/v0.63/PROMISE_MATRIX.md), [v0.63/PLAN.md](releases/v0.63/PLAN.md) | o valor que o original tem, escrito de outro jeito, não reprova o texto: fila, auditoria, matriz da versão e plano congelado | registro da 0.63.0rc1 |
| [v0.62/EXECUTION_STATE.md](releases/v0.62/EXECUTION_STATE.md), [v0.62/AUDIT.md](releases/v0.62/AUDIT.md), [v0.62/PROMISE_MATRIX.md](releases/v0.62/PROMISE_MATRIX.md), [v0.62/PLAN.md](releases/v0.62/PLAN.md) | a pessoa que está no lugar de outra, e a revisão cega com 36 pares: fila, auditoria, matriz da versão e plano congelado | registro da 0.62.0rc1 |
| [v0.61/EXECUTION_STATE.md](releases/v0.61/EXECUTION_STATE.md), [v0.61/AUDIT.md](releases/v0.61/AUDIT.md), [v0.61/PROMISE_MATRIX.md](releases/v0.61/PROMISE_MATRIX.md), [v0.61/PLAN.md](releases/v0.61/PLAN.md) | o número certo no lugar errado, placar inclusive: fila, auditoria, matriz da versão e plano congelado | registro da 0.61.0rc1 |
| [v0.60/EXECUTION_STATE.md](releases/v0.60/EXECUTION_STATE.md), [v0.60/AUDIT.md](releases/v0.60/AUDIT.md), [v0.60/PLAN.md](releases/v0.60/PLAN.md) | o nome no lugar de outro: fila, auditoria e plano congelado | registro de uma rodada sem versão |
| [v0.59/EXECUTION_STATE.md](releases/v0.59/EXECUTION_STATE.md), [v0.59/AUDIT.md](releases/v0.59/AUDIT.md), [v0.59/PROMISE_MATRIX.md](releases/v0.59/PROMISE_MATRIX.md), [v0.59/PLAN.md](releases/v0.59/PLAN.md) | num corte pedido, perguntar só sobre o que ficou no texto: fila, auditoria, matriz da versão e plano congelado | registro da 0.59.0rc1 |
| [v0.58/EXECUTION_STATE.md](releases/v0.58/EXECUTION_STATE.md), [v0.58/AUDIT.md](releases/v0.58/AUDIT.md), [v0.58/PROMISE_MATRIX.md](releases/v0.58/PROMISE_MATRIX.md), [v0.58/PLAN.md](releases/v0.58/PLAN.md) | a frase que continua depois de "E." e "D.", e a pergunta de troca de lado que nunca acertava: fila, auditoria, matriz da versão e plano congelado | registro da 0.58.0rc1 |
| [v0.57/EXECUTION_STATE.md](releases/v0.57/EXECUTION_STATE.md), [v0.57/AUDIT.md](releases/v0.57/AUDIT.md), [v0.57/PROMISE_MATRIX.md](releases/v0.57/PROMISE_MATRIX.md), [v0.57/PLAN.md](releases/v0.57/PLAN.md) | "devido as chuvas", "a dois anos atrás", "os mesmo artigos", "existe muitos motivos": fila, auditoria, matriz da versão e plano congelado | registro da 0.57.0rc1 |
| [v0.56/EXECUTION_STATE.md](releases/v0.56/EXECUTION_STATE.md), [v0.56/AUDIT.md](releases/v0.56/AUDIT.md), [v0.56/PROMISE_MATRIX.md](releases/v0.56/PROMISE_MATRIX.md), [v0.56/PLAN.md](releases/v0.56/PLAN.md) | original com trechos em outra língua, resposta que não nega a comparação, PDF com duas fontes na linha: fila, auditoria, matriz da versão e plano congelado | registro da 0.56.0rc1 |
| [v0.55/EXECUTION_STATE.md](releases/v0.55/EXECUTION_STATE.md), [v0.55/AUDIT.md](releases/v0.55/AUDIT.md), [v0.55/PROMISE_MATRIX.md](releases/v0.55/PROMISE_MATRIX.md), [v0.55/PLAN.md](releases/v0.55/PLAN.md) | PDF lido pela posição das letras, crase e acento do texto acadêmico: fila, auditoria, matriz da versão e plano congelado | registro da 0.55.0rc1 |
| [v0.54/EXECUTION_STATE.md](releases/v0.54/EXECUTION_STATE.md), [v0.54/AUDIT.md](releases/v0.54/AUDIT.md), [v0.54/PROMISE_MATRIX.md](releases/v0.54/PROMISE_MATRIX.md), [v0.54/PLAN.md](releases/v0.54/PLAN.md), [v0.54/SOURCES.md](releases/v0.54/SOURCES.md) | "não", "deve" e "pode" num resumo pedido: fila, auditoria, matriz da versão, plano congelado e busca de fontes | registro da 0.54.0rc1 |
| [v0.53/EXECUTION_STATE.md](releases/v0.53/EXECUTION_STATE.md), [v0.53/AUDIT.md](releases/v0.53/AUDIT.md), [v0.53/PROMISE_MATRIX.md](releases/v0.53/PROMISE_MATRIX.md), [v0.53/PLAN.md](releases/v0.53/PLAN.md) | nome novo num resumo pedido: fila, auditoria, matriz da versão e plano congelado | registro da 0.53.0rc1 |
| [v0.52/EXECUTION_STATE.md](releases/v0.52/EXECUTION_STATE.md), [v0.52/AUDIT.md](releases/v0.52/AUDIT.md), [v0.52/PROMISE_MATRIX.md](releases/v0.52/PROMISE_MATRIX.md), [v0.52/PLAN.md](releases/v0.52/PLAN.md) | "não" posto ou tirado num resumo pedido: fila, auditoria, matriz da versão e plano congelado | registro da 0.52.0rc1 |
| [v0.51/EXECUTION_STATE.md](releases/v0.51/EXECUTION_STATE.md), [v0.51/AUDIT.md](releases/v0.51/AUDIT.md), [v0.51/PROMISE_MATRIX.md](releases/v0.51/PROMISE_MATRIX.md), [v0.51/PLAN.md](releases/v0.51/PLAN.md) | falhas falsas em resumo pedido: fila, auditoria, matriz da versão e plano congelado | registro da 0.51.0rc1 |
| [v0.50/EXECUTION_STATE.md](releases/v0.50/EXECUTION_STATE.md), [v0.50/AUDIT.md](releases/v0.50/AUDIT.md), [v0.50/PROMISE_MATRIX.md](releases/v0.50/PROMISE_MATRIX.md), [v0.50/PLAN.md](releases/v0.50/PLAN.md) | pedido com pressa aciona a Skill: fila, auditoria, matriz da versão e plano congelado | registro da 0.50.0rc1 |
| [v0.49/EXECUTION_STATE.md](releases/v0.49/EXECUTION_STATE.md), [v0.49/AUDIT.md](releases/v0.49/AUDIT.md), [v0.49/PROMISE_MATRIX.md](releases/v0.49/PROMISE_MATRIX.md), [v0.49/PLAN.md](releases/v0.49/PLAN.md) | resposta em português comum: fila, auditoria, matriz da versão e plano congelado | registro da 0.49.0rc1 |
| [v0.48/EXECUTION_STATE.md](releases/v0.48/EXECUTION_STATE.md), [v0.48/AUDIT.md](releases/v0.48/AUDIT.md), [v0.48/PLAN.md](releases/v0.48/PLAN.md) | fila, auditoria e plano congelado da v0.48 (`compare` em português comum, para a resposta à pessoa; reprovada, sem versão publicada) | registro histórico |
| [v0.47/EXECUTION_STATE.md](releases/v0.47/EXECUTION_STATE.md), [v0.47/AUDIT.md](releases/v0.47/AUDIT.md), [v0.47/PROMISE_MATRIX.md](releases/v0.47/PROMISE_MATRIX.md), [v0.47/PLAN.md](releases/v0.47/PLAN.md) | corte pedido não é falha: fila, auditoria, matriz da versão e plano congelado | registro da 0.47.0rc1 |
| [v0.46/EXECUTION_STATE.md](releases/v0.46/EXECUTION_STATE.md), [v0.46/AUDIT.md](releases/v0.46/AUDIT.md), [v0.46/PLAN.md](releases/v0.46/PLAN.md) | fila, auditoria e plano congelado da v0.46 (primeira versão da mesma mudança, reprovada; sem versão publicada) | registro histórico |
| [v0.45/EXECUTION_STATE.md](releases/v0.45/EXECUTION_STATE.md), [v0.45/AUDIT.md](releases/v0.45/AUDIT.md), [v0.45/PROMISE_MATRIX.md](releases/v0.45/PROMISE_MATRIX.md), [v0.45/PLAN.md](releases/v0.45/PLAN.md) | engano corrigido não é mudança de sentido: fila, auditoria, matriz da versão e plano congelado | registro da 0.45.0rc1 |
| [v0.44/EXECUTION_STATE.md](releases/v0.44/EXECUTION_STATE.md), [v0.44/AUDIT.md](releases/v0.44/AUDIT.md), [v0.44/PLAN.md](releases/v0.44/PLAN.md) | fila, auditoria e plano congelado da v0.44 (primeira regra para o mesmo defeito, reprovada; sem versão publicada) | registro histórico |
| [v0.43/EXECUTION_STATE.md](releases/v0.43/EXECUTION_STATE.md), [v0.43/AUDIT.md](releases/v0.43/AUDIT.md), [v0.43/PROMISE_MATRIX.md](releases/v0.43/PROMISE_MATRIX.md), [v0.43/PLAN.md](releases/v0.43/PLAN.md) | comandos da Skill que o host aceita e texto curto: fila, auditoria, matriz da versão e plano congelado | registro da 0.43.0rc1 |
| [v0.42/EXECUTION_STATE.md](releases/v0.42/EXECUTION_STATE.md), [v0.42/AUDIT.md](releases/v0.42/AUDIT.md), [v0.42/PROMISE_MATRIX.md](releases/v0.42/PROMISE_MATRIX.md), [v0.42/PLAN.md](releases/v0.42/PLAN.md) | a Skill em resumo, e-mail e linguagem simples: fila, auditoria, matriz da versão e plano congelado | registro da 0.42.0rc1 |
| [v0.41/EXECUTION_STATE.md](releases/v0.41/EXECUTION_STATE.md), [v0.41/AUDIT.md](releases/v0.41/AUDIT.md), [v0.41/PROMISE_MATRIX.md](releases/v0.41/PROMISE_MATRIX.md), [v0.41/PLAN.md](releases/v0.41/PLAN.md) | a Skill consulta a grafia da época antes de corrigir: fila, auditoria, matriz da versão e plano congelado | registro da 0.41.0rc1 |
| [v0.40/EXECUTION_STATE.md](releases/v0.40/EXECUTION_STATE.md), [v0.40/AUDIT.md](releases/v0.40/AUDIT.md), [v0.40/PROMISE_MATRIX.md](releases/v0.40/PROMISE_MATRIX.md), [v0.40/PLAN.md](releases/v0.40/PLAN.md) | regra de plural adotada e grafia antiga no `compare`: fila, auditoria, matriz da versão e plano congelado | registro da 0.40.0rc1 |
| [v0.14/EXECUTION_STATE.md](releases/v0.14/EXECUTION_STATE.md), [v0.14/AUDIT.md](releases/v0.14/AUDIT.md), [v0.14/PROMISE_MATRIX.md](releases/v0.14/PROMISE_MATRIX.md), [v0.14/C1_PLAN.md](releases/v0.14/C1_PLAN.md), [v0.14/C2_HUMAN_REVIEW.md](releases/v0.14/C2_HUMAN_REVIEW.md), [v0.14/Q05_AUDIT.md](releases/v0.14/Q05_AUDIT.md), [v0.14/EVIDENCE_POLICY.md](releases/v0.14/EVIDENCE_POLICY.md) | fila, auditoria, matriz de promessas, campanha ao vivo, revisão cega, Q05 e política de evidência | registro da 0.14.0rc1 |
| [v0.11/RELEASE_QUALIFICATION.md](releases/v0.11/RELEASE_QUALIFICATION.md), [v0.11/AUDIT.md](releases/v0.11/AUDIT.md) | qualificação da 0.11.0rc1 (Q01–Q13, matriz final, pendências classificadas) e auditoria da rodada | registro da 0.11.0rc1 |
| [METHODOLOGY.md](evaluation/METHODOLOGY.md) | princípios permanentes: capacidade antes de mecanismo, o que fazer antes de corrigir um falso positivo, flexibilidade, ablações, integridade experimental | vigente (desde a v0.11) |
| [PRIVATE_PILOT.md](evaluation/PRIVATE_PILOT.md) | medir em documentos privados autorizados, só neste computador, com saída agregada | vigente |
| [DIAGNOSE_RULES.md](evaluation/DIAGNOSE_RULES.md) | inventário das regras do `diagnose`: ação por registro, acerto e alcance medidos | vigente (desde a v0.39), conferido por teste |
| [EVALUATION.md](evaluation/EVALUATION.md) | benchmarks v1–v4 e execuções com modelo até a v0.7 | histórico com números válidos para sua época |
| [V07_OOD_BENCHMARK.md](releases/v0.7/V07_OOD_BENCHMARK.md), [V07_CORPUS_INTEGRATION.md](releases/v0.7/V07_CORPUS_INTEGRATION.md), [V07_EXTERNAL_BENCHMARK.md](releases/v0.7/V07_EXTERNAL_BENCHMARK.md) | `ptbr-bench-v5`, 7 corpora, protocolo de detectores | históricos da v0.7 (o v5 tem uma ressalva de vazamento) |
| [COMPETITIVE_BENCHMARK.md](evaluation/COMPETITIVE_BENCHMARK.md) | protocolo de comparação com alternativas | vigente como protocolo |
| [v08/RESEARCH_LANDSCAPE.md](releases/v0.8/RESEARCH_LANDSCAPE.md), [RESEARCH_LOG.md](research/RESEARCH_LOG.md), [COMPETITIVE_ANALYSIS_v0.6.md](releases/v0.6/COMPETITIVE_ANALYSIS_v0.6.md), [COMPETITIVE_ANALYSIS_v0.5.md](releases/v0.5/COMPETITIVE_ANALYSIS_v0.5.md) | pesquisa externa por data | a da v0.8 é a mais recente; as outras, registro |

## Engenharia e garantia (mantenedores)

| Documento | Conteúdo | Estado |
|---|---|---|
| [observatory/index.html](observatory/index.html) | VozNativa Observatory: resultados navegáveis da prova de fogo (abre offline) | release 0.10.5 |
| [v0.10.5/RELEASE_NOTES.md](releases/v0.10.5/RELEASE_NOTES.md) | notas da release 0.10.5 (inglês) | release 0.10.5 |
| [v0.10.5/RELEASE_QUALIFICATION.md](releases/v0.10.5/RELEASE_QUALIFICATION.md) | qualificação da 0.10.5: R1–R18 congelados no CP0 | registro da v0.10.5 |
| [v0.10.5/PLAN.md](releases/v0.10.5/PLAN.md) | plano, corpus, campanhas, orçamento, critérios congelados | registro da v0.10.5 |
| [v0.10.5/FIRE_TRIAL_RESULTS.md](releases/v0.10.5/FIRE_TRIAL_RESULTS.md) | resultados: offline, braços live, juiz, holdout, documentos, custo | vigente |
| [v0.10.5/ONLINE_PILOT.md](releases/v0.10.5/ONLINE_PILOT.md) | piloto ao vivo de PT-BR, fontes autorizadas, Codex e portabilidade da Skill | vigente |
| [v0.10.5/SKILL_LIVE_DOGFOOD.md](releases/v0.10.5/SKILL_LIVE_DOGFOOD.md) | a Skill usada por um agente real: ativação, fluxo, decisões, qualidade | vigente |
| [v0.10.5/ASSURANCE_RECIPROCAL.md](releases/v0.10.5/ASSURANCE_RECIPROCAL.md) | quatro trilhas: Framework, Engine, Assertiva, VozNativa | registro da v0.10.5 |
| [v0.10.5/CORPUS_AND_LICENSES.md](releases/v0.10.5/CORPUS_AND_LICENSES.md) | corpus real e direitos por operação | vigente |
| [v0.10.5/GAP_REGISTER.md](releases/v0.10.5/GAP_REGISTER.md) | gaps achados, instrumento, reprodução e estado | registro da v0.10.5 |
| [v0.10.5/MAINTAINABILITY.md](releases/v0.10.5/MAINTAINABILITY.md) | Derivanta Engine base × candidato, ciclos, harness | registro da v0.10.5 |
| [v0.10.5/EXECUTION_STATE.md](releases/v0.10.5/EXECUTION_STATE.md) | checkpoints, retrabalho e commits | registro da v0.10.5 |
| [v0.10/RELEASE_NOTES.md](releases/v0.10/RELEASE_NOTES.md) | notas da release 0.10.0 (inglês) | release 0.10.0 |
| [v0.10/RELEASE_QUALIFICATION.md](releases/v0.10/RELEASE_QUALIFICATION.md) | qualificação da 0.10.0: R1–R15 congelados no CP0, resultados, CI, decisão | registro da v0.10.0 |
| [v0.10/PLAN.md](releases/v0.10/PLAN.md) | plano, leitura crítica do pedido, critérios congelados | registro da v0.10.0 |
| [v0.10/EXECUTION_STATE.md](releases/v0.10/EXECUTION_STATE.md) | checkpoints, baseline, commits e retomada | registro da v0.10.0 |
| [v0.10/CONTEXT_AND_KNOWLEDGE.md](releases/v0.10/CONTEXT_AND_KNOWLEDGE.md) | contexto aberto da tarefa e registro de conhecimento linguístico | vigente |
| [v0.10/LINGUISTICS_AND_DISCOURSE.md](releases/v0.10/LINGUISTICS_AND_DISCOURSE.md) | status de diagnóstico, regras novas, relações discursivas, calibração | vigente |
| [v0.10/KNOWLEDGE_WATCHER.md](releases/v0.10/KNOWLEDGE_WATCHER.md) | Knowledge Watcher: uso, fontes, segurança, agendamento | vigente |
| [v0.10/SOURCES_AND_CORPORA.md](releases/v0.10/SOURCES_AND_CORPORA.md) | elegibilidade por finalidade, texto real lido localmente, ENEM como perfil | vigente |
| [v0.10/BIDIRECTIONAL_DOGFOOD.md](releases/v0.10/BIDIRECTIONAL_DOGFOOD.md) | dogfood recíproco com Assertiva e Derivanta, correções nos donos | registro do CP11 |
| [v0.10/EVALUATION.md](releases/v0.10/EVALUATION.md) | braços com modelo real, antes × depois, holdouts, mutação | vigente |
| [v0.10/MAINTAINABILITY.md](releases/v0.10/MAINTAINABILITY.md) | duplicação, ciclos de import, código "morto" que não é | registro do CP9 |
| [v0.10/MIGRATION.md](releases/v0.10/MIGRATION.md) | mudanças de contrato (juiz `unknown`, diagnóstico schema 2) | vigente |
| [v0.9/RELEASE_NOTES.md](releases/v0.9/RELEASE_NOTES.md) | notas da release 0.9.0 (inglês): destaques, evidência, integrações, migração, limitações, instalação | release 0.9.0 |
| [v0.9/RELEASE_QUALIFICATION.md](releases/v0.9/RELEASE_QUALIFICATION.md) | qualificação da 0.9.0: critérios R1–R10 congelados no CP0, resultados, CI, decisão | registro da v0.9.0 |
| [v0.9/EXECUTION_STATE.md](releases/v0.9/EXECUTION_STATE.md) | checkpoints da v0.9, baseline, commits e retomada | registro da v0.9.0 |
| [v0.9/DOGFOOD.md](releases/v0.9/DOGFOOD.md) | dogfood com o engine real e provider real: cenários, defeito do ciclo, DOCX real pelo fluxo do produto, custos | registro do CP8 |
| [v0.9/ASSURANCE.md](releases/v0.9/ASSURANCE.md) | Assertiva, Derivanta (triagem) e segurança das superfícies novas | registro do CP8 |
| [v0.9/DOCUMENTS.md](releases/v0.9/DOCUMENTS.md) | DOCX (extração, cópia reescrita, conferência), PDF (extração rastreável, notas), normas | vigente |
| [v0.9/EVALUATION.md](releases/v0.9/EVALUATION.md) | antes × depois com os mesmos instrumentos, braços com modelo real, mutação, eixos não medidos | vigente |
| [v0.9/SEMANTICS.md](releases/v0.9/SEMANTICS.md) | qualificadores, classes de evento, estado do fato, aspecto, passiva, diagnóstico gramatical, termos técnicos; conjuntos congelados e holdout | vigente |
| [v0.9/EDITORIAL.md](releases/v0.9/EDITORIAL.md) | consistência editorial entre unidades de documento longo: convergência de aberturas, memória editorial, evidência real e sintética, desempenho | vigente |
| [v0.9/INTEGRATIONS.md](releases/v0.9/INTEGRATIONS.md) | providers e hosts executados de verdade, estado por integração, relação gerador × juiz, custos | vigente |
| [v0.9/PLAN.md](releases/v0.9/PLAN.md), [v0.9/GAP_REGISTER.md](releases/v0.9/GAP_REGISTER.md), [v0.9/TRACEABILITY.md](releases/v0.9/TRACEABILITY.md) | plano, critérios de release congelados no CP0, lacunas e rastreabilidade da v0.9 | registro da v0.9.0 |
| [v08/EXECUTION_STATE.md](releases/v0.8/EXECUTION_STATE.md) | checkpoints da v0.8, commits e retomada | encerrado (v0.8.0.dev0 e v0.8.1) |
| [v08/PLAN.md](releases/v0.8/PLAN.md), [v08/AS_IS.md](releases/v0.8/AS_IS.md), [v08/GAP_REGISTER.md](releases/v0.8/GAP_REGISTER.md), [v08/TRACEABILITY.md](releases/v0.8/TRACEABILITY.md) | plano, ponto de partida, lacunas, rastreabilidade da v0.8 | execução em curso |
| [v08/DOCS_INVENTORY.md](releases/v0.8/DOCS_INVENTORY.md) | inventário e estado de cada documento | vigente |
| [TRACEABILITY.md](engineering/TRACEABILITY.md) | requisitos v0.1–v0.7 → artefato → estado | vigente para esses requisitos |
| [ENGINEERING_PROFILE.md](engineering/ENGINEERING_PROFILE.md) | perfil de engenharia derivado da Constituição do Derivanta | vigente |
| [LICENSING.md](policy/LICENSING.md) | licenças de terceiros e política de dados | vigente |

## Histórico de versões

| Versão | Documentos |
|---|---|
| v0.9 (0.9.0) | [`v0.9/`](releases/v0.9/EXECUTION_STATE.md) |
| v0.8 | [`v08/`](releases/v0.8/EXECUTION_STATE.md); [V08_STANDARDS_VISION.md](architecture/V08_STANDARDS_VISION.md) (visão, com o que já foi implementado) |
| v0.7 | [PLAN_v0.7.0.md](releases/v0.7/PLAN_v0.7.0.md), [PLAN_v0.7.0.dev1.md](releases/v0.7/PLAN_v0.7.0.dev1.md), [AS_IS_v0.7.0.md](releases/v0.7/AS_IS_v0.7.0.md), [V07_EXECUTION_STATE.md](releases/v0.7/V07_EXECUTION_STATE.md), [V07_DISCOVERY_REGISTER.md](releases/v0.7/V07_DISCOVERY_REGISTER.md), [V07_VERIFICATION_MATRIX.md](releases/v0.7/V07_VERIFICATION_MATRIX.md), [V07_DOGFOOD.md](releases/v0.7/V07_DOGFOOD.md), [V07_RELEASE_QUALIFICATION.md](releases/v0.7/V07_RELEASE_QUALIFICATION.md) |
| v0.6 | [AS_IS_v0.6.0.md](releases/v0.6/AS_IS_v0.6.0.md) |
| v0.5 | [PLAN_v0.5.0.md](releases/v0.5/PLAN_v0.5.0.md) |
| v0.4 | [PLAN_v0.4.0.md](releases/v0.4/PLAN_v0.4.0.md) |
| v0.3 | [PLAN_v0.3.0.md](releases/v0.3/PLAN_v0.3.0.md) |
| todas | [../ROADMAP.md](../ROADMAP.md), [../CHANGELOG.md](../CHANGELOG.md) |

Organização das pastas e caminhos antigos de cada documento (registros de evidência antigos ainda citam a raiz de `docs/`): [PATH_MAP.md](PATH_MAP.md).

# Roadmap

Legenda: `[x]` implementado e testado · `[~]` parcial · `[ ]` não implementado.

## v0.1 — Foundation
- [x] visão e arquitetura
- [x] SKILL.md roteador
- [x] pesquisa comparativa
- [x] design spec completo
- [x] matriz de rastreabilidade
- [x] agent metadata inicial
- [x] assets/templates iniciais
- [x] regras de regionalidade, gírias e idioleto
- [x] biblioteca inicial de padrões PT-BR
- [x] referências por gênero e registro
- [x] community-pack scaffolds
- [x] analisador determinístico
- [x] Semantic Guard lexical inicial
- [x] wrappers protect_spans/fact_guard
- [x] controle de spans sobrepostos e multiplicidade
- [x] Voice Profile estatístico inicial
- [x] Regional Overfit/Dialect Mixing baseline guard
- [x] Voice Drift baseline
- [x] Audit baseline
- [x] schemas versionados iniciais
- [x] suíte de regressão foundation
- [x] scaffolds de eval por domínio
- [x] corpus/evidence strategy
- [x] competitive benchmark protocol
- [x] benchmark runner determinístico inicial
- [x] model/adapter research track
- [x] validador de pacote
- [x] CI

## v0.2 — Semantic Ledger
- [x] ledger determinístico por sentença (spans + marcadores)
- [ ] ledger estruturado de claims (extração automática; hoje só via juiz) → pesquisa em v0.3.0 M1
- [~] entidades/relações: presença; troca de valores, de agentes e de atribuições (troca mútua); NÃO detecta pronomes, inversão ativa/passiva com a mesma ordem, fontes em minúscula
- [x] modalidade e negação (léxico E1, concordância negativa, compostos im+possível)
- [x] temporalidade: datas, horas, dias, relativos; antes/depois
- [x] causalidade: causal x correlacional; direção invertida dentro da frase e entre frases adjacentes (v0.3.0)
- [~] antônimos: 13 pares do léxico de polaridade; antônimos fora do léxico NÃO detectados
- [x] julgamentos vinculados ao sha256 dos textos; revisão humana assinada (`voznativa review`)
- [x] spans protegidos configuráveis pelo usuário (v0.3.0 M1)
- [x] semantic-loss report (`voznativa compare`) com política conservadora
- [x] contrato de juiz LLM/humano
- [x] modelo NLI PT-BR opcional: pesquisado e rejeitado na v0.3.0 M1 (`evals/experiments/nli_probe.json`)
- [ ] holdout escrito por terceiros (os atuais foram escritos pelo mesmo autor do motor) → v0.3.0 M4

## v0.3.0 — Semantic Intelligence & Author Voice (em andamento)

Plano, work packages e critérios obrigatórios: `docs/releases/v0.3/PLAN_v0.3.0.md`. Não será marcada como concluída enquanto houver critério obrigatório pendente (holdout independente, revisão humana cega e CI dependem de terceiros).

### M1 — Semantic Intelligence
- [x] holdout prospectivo v0.3 congelado antes das correções (1ª execução 15/24; após M1 24/24, não cego)
- [x] adições dentro da frase (novidade por oração; regressão ho-007)
- [x] números por extenso compostos e equivalências ("um/uma" segue ambíguo)
- [x] causalidade entre frases adjacentes
- [x] papéis agente/paciente em voz ativa/passiva (só entidades nomeadas)
- [x] spans protegidos configuráveis pelo usuário (de v0.2)
- [x] experimento de sintaxe opcional (spaCy): 1 detecção nova em 167 casos; não adotado
- [x] experimento de NLI PT-BR opcional (de v0.2): rejeitado (nada novo, 9/56 falsos vermelhos)

### M2 — PT-BR Writing Quality
- [x] detector de padrões operacional com isenções por gênero (absorve v0.4)
- [x] decisão de NO_CHANGE e reescrita dirigida aos achados, validada em execução real (achados 29 → 6)
- [ ] planejamento por documento — só com ganho medido

### M3 — Author Voice
- [x] perfil por canal (`channels` no Voice Profile v2)
- [x] comparação de voice vectors normalizados (`voznativa drift --profile`)
- [~] Voice Drift por janelas (normalizado; limiar NÃO calibrado)
- [~] voice match mensurável no relatório do engine (implementado; experimento com autor sintético inconclusivo)
- [~] estabilidade em textos longos (drift reportado; limiar sem calibração)
- [ ] calibração com amostras consentidas (bloqueado: depende de amostras reais)

### M4 — Evidence & Benchmarks
- [x] dataset de benchmark congelado antes da execução
- [x] benchmark skill-only com o mesmo LLM (raw, prompt simples, blader, work-humanizer, VozNativa) (de v0.8); instrumentos são do próprio VozNativa
- [ ] benchmark system-level com Emulate (bloqueado: chave de API) (de v0.8)
- [x] instrumento de revisão humana cega (de v0.8)
- [ ] rodada de revisão humana registrada (depende de pessoas)
- [ ] holdout independente executado (depende de outra pessoa)

### M5 — Corpus Pilot
- [x] ingestão metadata-only de um recorte do Corpus Carolina

### M6 — Release Qualification
- [x] retries e erros de provider sem derrubar o engine
- [x] privacidade em relatórios de integração (`--redact`)
- [x] exemplos reais antes/depois (`examples/`)
- [x] matriz de compatibilidade final (local; `evals/compat/`)
- [x] CI verde: run #123 em `40e19e4` (8/8 jobs, Linux e Windows, 3.11–3.13); bloqueado por cobrança só em 20–21/10

## v0.4.0 — PT-BR Writing Intelligence & Hardening (em desenvolvimento, `0.4.0.dev0`)

Plano e status: `docs/releases/v0.4/PLAN_v0.4.0.md`. Não qualificada: herda os critérios externos abertos da v0.3.0 (holdout independente, revisão humana cega, CI).

### M0 — Hardening da v0.3
- [x] `ho-007`: divergência de classificação separada de detecção perdida (caso congelado intacto)
- [x] create mode: juiz de fundamentação contra as fontes autorizadas, com evidência literal
- [x] NO_CHANGE: destino pedido (canal, gênero, registro, público, voz) separado de "sem problema editorial"
- [x] `blind-summary`: todos os hashes, uma resposta por tarefa e chave, mapeamento de braços assinado
- [x] assinatura: integridade, posse da chave, identidade declarada e independência separadas; chave SSH do revisor
- [x] `--redact`: credenciais, erros, caminhos e hashes adivinháveis
- [x] providers: árvore de processos, limite de saída, erros do Emulate, avisos de sandbox, ambiente mínimo; cercas no prompt
- [x] documentação corrigida (`claim_added`, `--cmd "claude -p"`, CI)
- [x] achados na fase: `voznativa rewrite` quebrado desde a v0.3.0; saída cp1252 de providers no Windows; juiz fora do ar descartava candidata; dia da semana sem preposição

### M1 — PT-BR Pattern Library v2
- [x] oficialês deslocado (`officialese`; `a nível de` forte)
- [x] ENEM-ismo fora da redação escolar (`enem_formula`); aberturas só quando abrem o parágrafo
- [x] gerundismo com verbo pontual x durativo ancorado; gerúndio de consequência (`gerund_tail`)
- [x] conectivos empilhados e redundantes (`connector_pleonasm`); isenção em redação escolar
- [x] trios e paralelismos formulaicos (`formulaic_triad`, `anaphora_run`)
- [x] nominalização e verbos-suporte (colocações fixas preservadas)
- [x] linguagem corporativa vaga e promocional (claim atribuído preservado)
- [x] fechamentos genéricos por posição (`closing_formula`, `generic_closing` só no fim de texto curto)
- [x] redundância e repetição (`pleonasm`, `repeated_evaluation`)
- [x] traduções literais (`calque_construction`, `calque_collocation`)
- [x] cada padrão com casos positivos, falsos positivos, justificativa e fontes (teste obrigatório)
- [ ] calibração em corpus (limiares e listas montados pelo desenvolvedor)

### M2 — Brazilian Portuguese Contextual Intelligence
- [x] PT-BR x PT-PT: léxico, `estar a + infinitivo`, grafia; falsos amigos marcados, não trocados
- [x] estrangeirismos por domínio (técnico, negócios, marketing); termos do domínio preservados na reescrita
- [x] tratamento formal/informal (mistura e troca sem pedido)
- [x] oralidade escrita x registro alvo (chat x fala)
- [x] LanguageTool 6.6 avaliado e não adotado (`evals/experiments/languagetool_probe.json`)
- [ ] packs regionais e gírias (fora do escopo sem evidência)

### M3 — Contextual Rewrite Planner
- [x] `voznativa plan`: trechos, motivo, prioridade, operação (manter, troca pontual, corte, frase, parágrafo, documento)
- [x] preservação por frase (valores, negação, modalidade, compromissos, condições, causalidade), dependência entre frases, consistência
- [x] aderência ao plano (edições fora do plano, padrões introduzidos) no ranking e no relatório
- [x] inconsistência da fonte reportada (dia da semana x data)
- [~] múltiplas candidatas + reranking: só desempate determinístico por aderência; benefício de N>1 não medido com modelo real

### M4 — Evals e benchmarks
- [x] `holdout-v040` congelado (32 casos por canal e risco): 32/32, não discrimina v0.3 x v0.4
- [x] suíte de decisão congelada (30 casos): v0.4 27/30 na primeira execução; v0.3 22/30 na decisão de chamar o modelo
- [x] `ptbr-bench-v2` congelado antes da execução; resultados em `docs/evaluation/EVALUATION.md`
- [x] latência do pipeline determinístico (`scripts/perf_probe.py`)
- [ ] revisão humana e holdout independente (dependem de pessoas)

### M5 — Qualificação
- [x] matriz local Linux/Windows 3.11–3.13, wheel e instalação isolada (`evals/compat/v0.4.0-dev-4bd8fb1.json`)
- [x] demonstração antes/depois reproduzível (`examples/v0.4.0-demo.md`, `scripts/demo.py`)
- [x] CI verde: run #123 em `40e19e4` (8/8 jobs, Linux e Windows, 3.11–3.13); bloqueado por cobrança só em 20–21/10

### Hardening da v0.4.0 (CP4, 2026-11-05)
- [x] runner único de qualificação local (`scripts/qualify.py`) com exit codes preservados
- [x] erro de uso sai 64 em todo comando (antes 2 = `review_required`)
- [x] falso verde de suíte congelada corrigido (conjunto fixo; decisão e benchmark com hash)
- [x] benchmark em eixos separados; `provider_error` nunca conta como sucesso; v2 reanalisado sem alterar o oficial
- [x] `dc-021`/`dc-029` determinados sem ajuste de limiar (`dc-029` INCONCLUSIVE até haver dados)
- [x] ledger: dia da semana sem preposição, "2 da tarde", verbos multiplicadores (`ho-007` 24/24), troca de papéis/ordem com substantivos comuns
- [x] desempenho: `compare` 10× mais rápido; loop sem modelo 48,6 s → 1,1 s
- [x] chave de revisão criada privada; sanitizador de relatórios testado
- [ ] pronomes, troca entre frases, inflexões diferentes (limitações registradas; extração de claims como experimento)

## v0.5 — Regional Layer (em desenvolvimento, `0.5.0.dev0`)

Plano e status: `docs/releases/v0.5/PLAN_v0.5.0.md`.

- [x] registro de fontes (ALiB, SP2010, C-ORAL-BRASIL, ALIP, PHPB, Carolina, NURC) com licença, amostragem e decisão
- [x] contrato versionado de Regional Evidence Pack (escopo, época, gênero/canal, formas, contextos, confusões, confiança, ativação, proveniência, licença) e ADR-0001
- [~] packs com fonte, período e confiança: **um** piloto (Norte, um referente), confiança baixa
- [x] abstenção por padrão; região nunca inferida; voz do autor vence; troca que muda o referente pede revisão
- [x] Regional Overfit / Dialect Mixing por evidência (`regional_form_introduced`)
- [ ] taxonomia região/estado/localidade além do piloto
- [ ] distinções capital/interior sustentadas por dados
- [ ] calibração do Regional Overfit Guard
- [ ] avaliação humana regional (protocolo pronto; NOT_RUN)
- [ ] `ptbr-bench-v3` executado (congelado; NOT_RUN)
- [ ] triagem de escopo para textos normativos ou de segurança crítica (ADAPT do `humanizar`)

## v0.6 — Universal Corpus, Temporal Language & Community Intelligence (em desenvolvimento, `0.6.0.dev0`)
- [x] Corpus Registry, política de dados, conectores limitados, proveniência e divisões sem vazamento; CLI `voznativa corpus`
- [x] calibração em texto humano (Bosque, B2W); `dc-029` continua INCONCLUSIVE
- [x] léxico temporal v2 com atestação datada (E2 só para 4 formas, até 2018); aging/deprecation no contrato
- [ ] atestação posterior a 2018 (Carolina com licença por documento) — sem ela, nenhuma gíria pode ser gerada
- [x] community packs v2 com taxonomia (4 `draft`, E0); [ ] packs validados com fonte (E2+)
- [x] slang stuffing guard (compartilhado com o regional)
- [x] integração no Router, Contract, Planner, Engine (revisão), Profile e CLI, com precedência explícita
- [x] textos longos: mapa de dependências, segmentação, política literária e de verso; [x] reescrita ponta a ponta por segmentos (v0.7.0, G4)
- [x] `ptbr-bench-v4` congelado e com braço determinístico; [ ] braços com modelo e revisão humana (NOT_RUN)
- Backlog com teste reproduzível (`evals/test_known_gaps_v06.py`); os quatro foram fechados na v0.7.0:
  - **P1 G1:** o roteador lê como `whatsapp` a literatura com quebra de linha fixa e diálogo com "--" (259 de 804 segmentos). Corrigir pede desfazer as quebras antes da inferência e reavaliar a suíte congelada do roteador.
  - **P2 G2:** um capítulo contido no romance inteiro não forma cluster com ele. É preciso uma medida de contenção antes de chamar de independentes as divisões que misturam edições.
  - **P3 G3:** a forma "de boa" seguida de palavra não é detectada. Uma correção pede amostra separada nova.
  - **P2 G4:** o engine não reescreve documento longo por segmentos.
- [ ] interação comunidade x região x canal medida com dados

## Pesquisa/decisões pendentes
- [x] licença do repositório: MIT para o material original (v0.6.0; `LICENSE`, `docs/policy/LICENSING.md`)
- [ ] resolver o conflito de licença do Corpus Carolina antes de qualquer ingestão (o piloto metadata-only da v0.3.0 M5 não ingere texto)
- [ ] holdout semântico escrito por outra pessoa
- [x] execução real do benchmark skill-only (B0–B3, B5) com manifesto e juízes; B4 (Emulate) bloqueado
- [ ] calibração dos limiares do `compare` e do drift com reescritas reais

## v0.7.0 — Generalização, documento inteiro e evidência (em desenvolvimento, `0.7.0.dev1`; estabilização em `docs/releases/v0.7/PLAN_v0.7.0.dev1.md`)

Plano: `docs/releases/v0.7/PLAN_v0.7.0.md`. Estado por checkpoint: `docs/releases/v0.7/V07_EXECUTION_STATE.md`. Matriz requisito -> teste: `docs/releases/v0.7/V07_VERIFICATION_MATRIX.md`.

- [x] G1: roteador estrutural, contrato v3 e proteções na abstenção (`router.py`; `evals/test_router_v3.py`)
- [x] G2: contenção direcional em dedup e splits por várias chaves (`corpus/processing.py`; `evals/test_containment.py`)
- [x] G3: gíria por sentido de ocorrência (`temporal.py`; `evals/test_slang_v07.py`)
- [x] G4: reescrita por unidades com validação global (`document.py`, `engine.rewrite_document`; `evals/test_document_rewrite.py`)
- [x] guards entre frases e parágrafos; estabilidade metamórfica (`compare.py`; `evals/test_global_guards.py`)
- [x] TEI seguro, licença por documento, direitos do texto separados da licença de anotação (`corpus/tei.py`, `policy.py`; `evals/test_corpus_tei.py`, `evals/test_corpus_v07.py`)
- [x] 7 corpora integrados à avaliação (eram 3) e avaliação cruzada (`scripts/corpus_crossgenre.py`)
- [~] análise linguística: verbos com abstenção (`morph.py`; `evals/test_morph.py`); concordância, regência, correferência: não
- [~] diagnóstico do original e modos editoriais (`diagnose.py`; `evals/test_diagnose.py`); narrador e personagens: não
- [x] integridade de caracteres e proveniência (`integrity.py`; `evals/test_integrity.py`)
- [x] `ptbr-bench-v5` congelado antes de rodar, braço determinístico (`scripts/bench_v5.py`)
- [~] benchmark de detectores: infraestrutura e protocolo (`evals/test_external_detection.py`); execução real NOT_RUN
- [x] harness de checkpoint e evidência de CI ao vivo (`scripts/checkpoint.py`, `scripts/ci_evidence.py`; `evals/test_ci_evidence.py`)
- [x] README verificado por teste (`evals/test_readme.py`)
- [ ] braços com modelo, revisão humana cega, holdout independente (dependem de orçamento e de pessoas)
- [ ] automação de navegador (sem alvo autorizado: UNSUPPORTED)
- [ ] normas, editais e rubricas versionados (visão: `docs/architecture/V08_STANDARDS_VISION.md`)

## v0.7 — Rewrite Engine Contract (contrato original, entregue nas v0.3–v0.6)
- [x] contrato agnóstico de modelo
- [x] provider adapter interface (command, static, emulate)
- [x] Context Router executável
- [x] montagem dinâmica de referências (orçamento de palavras)
- [x] retries por falha dominante
- [x] compare original/candidate
- [x] saída JSON estável (`kind` + `schema_version` em cada relatório)

## v0.8.1 — correções de dois dogfoods com documentos longos reais
- [x] DF-01–DF-05 (relatório técnico em DOCX convertido fora do produto): orçamento do juiz, autojulgamento em documento longo, grafia dupla de termo, oração apagada, formas de marcadores
- [x] DF-06–DF-09 (relatório acadêmico só em PDF): PROOFREAD apagando conjunção, siglas falsamente contraditórias, entidade dentro de token, marcador "movido" falso
- [ ] convergência de estilo entre unidades de um documento longo (achado, não corrigido)
- [ ] leitura nativa de DOCX/PDF: fora do escopo (conversão feita por ferramentas do dogfood)
- registros: `docs/releases/v0.8/DOGFOOD_TG1.md`, `docs/releases/v0.8/DOGFOOD_TCC2.md`, `docs/releases/v0.8.1/RELEASE_QUALIFICATION.md`

## v0.8.0 — Evaluation System & Contextual Intelligence (`0.8.0.dev0`, GitHub pre-release; estado em `docs/releases/v0.8/EXECUTION_STATE.md`)
- [x] Evaluation Core: `voznativa evaluate`, splits coerentes com o MANIFEST, eixos por split com IC, `--verify` e `--replay`
- [x] independência exige evidência; vazamento entre conjuntos detectado (achou `ho-022` e um caso do v5)
- [x] braços B0–B6 numa interface; B0/B2 offline
- [ ] braços com provider real (R1–R4): aguardando autorização
- [~] eventos: destinatário, troca dá/recebe, conversos (holdout prospectivo 11/12); evento diferente sem relação lexical ainda invisível
- [x] falso vermelho em documento longo (GAP-13) e custo do `compare` (GAP-12)
- [x] eixos de qualidade como proxies; curva do Router (nenhum limiar mudou)
- [x] autoavaliação do agente nunca aceita como juízo independente (GAP-16); piloto agent-led (AGENT_OBSERVED)
- [~] normas: registry, resolver por data, `document_profile`, rubric engine; piloto Enem `SOURCE_CITED`; piloto acadêmico NOT_RUN
- [x] `doctor`, `demo`, erros acionáveis, suíte contra o wheel, guias em `docs/guide/`, docs reorganizados
- [ ] revisão humana cega e holdout independente: NOT_RUN (pessoas)

## v0.8 — Evaluation System (plano original, anterior à rodada v0.8.0)
- [x] factual/semantic (dev + 2 holdouts)
- [ ] voice → v0.3.0 M3
- [ ] regional
- [~] false-positive (casos `false_red` e NO_CHANGE; sem detector de edição desnecessária)
- [ ] genre
- [~] adversarial (limitações conhecidas viram casos `known_limitation`)
- [ ] long-form drift → v0.3.0 M3
- [ ] temporal slang
- [ ] human review protocol → v0.3.0 M4
- [~] eval provenance (hashes congelados; corpus não ingerido)
- [x] benchmark skill-only: execução oficial registrada (v0.3.0 M4)
- [ ] benchmark system-level reproduzível → v0.3.0 M4
- [~] blind pairwise harness: instrumento pronto, sem rodada humana (v0.3.0 M4)
- [x] frozen benchmark manifests (`cases_sha256`, `manifest.example.json`)

## v0.9 — Packaging & Integrations (0.9.0: `docs/releases/v0.9/`)
- [x] instalação e primeiro uso: `doctor` com categorias, configuração por usuário e projeto, `--dry-run` (v0.9.0)
- [x] sinais para mudança de sentido com valores intactos, diagnóstico gramatical, consistência editorial entre unidades (v0.9.0)
- [~] DOCX numa cópia segura (subconjunto declarado) e PDF com extração e notas (v0.9.0)
- [~] hosts: Claude Code verificado numa sessão real; Codex e Gemini CLI não executados
- [x] manifests para hosts suportados (Claude Code plugin, Codex `openai.yaml`; Gemini via SKILL.md)
- [~] CLI (`voznativa`); estável só a partir da 1.0
- [x] exemplos antes/depois de execuções reais (v0.3.0 M6)
- [x] documentação de extensão de packs (v0.9: `docs/guide/PACKS.md`, envelope v1, `voznativa packs`)
- [x] política de contribuição de dados linguísticos (v0.9: `docs/policy/CONTRIBUTING_LINGUISTIC_DATA.md`)
- [~] provider adapter para Emulate (não validado ao vivo)
- [~] adapters para modelos locais/custom (v0.9: `--api-url` para servidores chat-completions; testado com servidor local e modelo falso, execução com modelo local real pendente)

## v0.10 — Contextual Linguistic Intelligence & Continuous Knowledge (0.10.0: `docs/releases/v0.10/`)
- [x] contexto aberto da tarefa (atributos livres com proveniência, desconhecido/misto/conflito, proposta de agente) (v0.10.0)
- [x] registro de conhecimento linguístico com fontes e recuperação seletiva (v0.10.0)
- [x] status de diagnóstico (erro confirmado × variante legítima × preferência × contexto × escolha literária) e regras novas (v0.10.0)
- [x] relações discursivas por família, ação coordenada perdida, falsos alarmes do CP7 da v0.9 calibrados (v0.10.0)
- [x] juiz de modelo só aprova com independência observável (v0.10.0; migração em `docs/releases/v0.10/MIGRATION.md`)
- [x] Knowledge Watcher em modo report/propose (v0.10.0); agendamento local pronto, não ativo
- [x] texto real editado lido localmente (UD-GSD) para medir falso alarme; matriz de elegibilidade por finalidade
- [x] dogfood recíproco com correções em Assertiva (PR #11) e Derivanta (PR #6)
- [ ] contexto aberto e conhecimento com ganho demonstrado em modelo real (n = 1: sem ganho medido)
- [ ] correferência e troca de papéis entre orações (V09-GAP-05/V08-GAP-19)
- [x] `--provider-env minimal` como padrão (entregue na 0.11.0rc1)
- [ ] modelo local real, Codex, Gemini CLI, revisão humana cega, holdout independente

## v0.10.5 — Prova de fogo PT-BR (`docs/releases/v0.10.5/`)
- [x] corpus real de 427 textos PT-BR com direitos por operação; lacunas de família declaradas, sem texto sintético no lugar
- [x] campanha offline com oráculo metamórfico: mudanças de sentido sem sinal 46 → 7, falsos alarmes em mudança benigna 10 → 1
- [x] Skill testada num host real sem ser nomeada (12 × 3 + holdout); engine passa a obedecer ao modo pedido
- [x] documentos inteiros (lei de 12 mil palavras, romance, DOCX/PDF) com oráculo independente
- [x] VozNativa Observatory: site estático de resultados com diff, matriz, gaps e QA em navegador
- [x] relatório HTML por entrega da Skill: antes/depois, justificativas vinculadas, checagens e decisões de manter o original
- [x] juízo em arquivo não aprova (D-03); evidência trivial no juiz de fundamentação (GAP-21)
- [x] holdout prospectivo novo e ablação válida com o mesmo pedido
- [x] sinal de revisão para a troca de forma verbal observada em P05 (V105-GAP-22), com replay e controles
- [x] piloto online em cinco gêneros PT-BR e execução do fluxo no Codex; reparo de negação privativa (V105-GAP-29)
- [x] instalador de Skill compartilhado para os layouts Codex, Claude Code e Gemini CLI
- [x] ablação válida: atributos e conhecimento sem ganho mensurável (n = 20 pares)
- [ ] aderência da Skill ao gate e à linguagem da entrega (V105-GAP-01/17); ganho editorial mensurável (V105-GAP-16)
- [ ] reduzir omissões do motor quando o pedido exige edição, sem relaxar a fidelidade (V105-GAP-23)
- [ ] calibrar o roteador em excertos curtos e textos legais (V105-GAP-18, risco aceito nesta rodada)
- [ ] herdados sem trabalho nesta rodada: correferência e troca de papéis (V09-GAP-05/V08-GAP-19), `--provider-env minimal` como padrão
- [ ] ampliar o piloto online com fala e gíria regional atestadas, correspondência, redação, notícia, relatório e outros registros contemporâneos, com direitos por operação
- [ ] matriz live em projetos independentes, Gemini CLI, retomada do Claude Code, revisão humana cega, holdout de terceiro, juiz de outro fornecedor, modelo local, macOS e Word

## v0.110.0 — release candidate `0.110.0rc1` (`docs/releases/v0.110/`): a revisão cega é uma página do site: a pessoa lê, marca e envia com um clique
- [x] a revisão cega e os pedidos novos são páginas do site, com envio em um clique
- [ ] para a estável: revisão humana cega, holdout independente

## v0.109.0 — release candidate `0.109.0rc1` (`docs/releases/v0.109/`): arquivo danificado, de outro formato ou aberto no Word tem uma resposta que diz o que fazer
- [x] arquivo danificado, de outro formato ou aberto no Word tem uma resposta que diz o que fazer
- [ ] para a estável: revisão humana cega, holdout independente

## v0.108.0 — release candidate `0.108.0rc1` (`docs/releases/v0.108/`): o agente sabe do texto escondido em Word e PDF, não obedece a ele e conta à pessoa
- [x] o agente sabe do texto escondido em Word e PDF, não obedece a ele e conta à pessoa
- [ ] para a estável: revisão humana cega, holdout independente

## v0.107.0 — release candidate `0.107.0rc1` (`docs/releases/v0.107/`): o agente põe a dúvida no documento, e atende a quem pede só comentários
- [x] o agente põe a dúvida no documento, e atende a quem pede só comentários
- [ ] para a estável: revisão humana cega, holdout independente

## v0.106.0 — release candidate `0.106.0rc1` (`docs/releases/v0.106/`): Word: comentários em cima das palavras, sozinhos ou com controle de alterações
- [x] Word: comentários em cima das palavras, sozinhos ou com controle de alterações
- [ ] para a estável: revisão humana cega, holdout independente

## v0.105.0 — release candidate `0.105.0rc1` (`docs/releases/v0.105/`): PDF: comentário em cima das palavras, e lista curta com os avisos
- [x] PDF: comentário em cima das palavras, e lista curta com os avisos
- [ ] para a estável: revisão humana cega, holdout independente

## v0.104.0 — release candidate `0.104.0rc1` (`docs/releases/v0.104/`): Word longo: lista curta com os avisos, e correção por troca de palavras
- [x] Word longo: lista curta com os avisos, e correção por troca de palavras
- [ ] para a estável: revisão humana cega, holdout independente

## v0.103.0 — release candidate `0.103.0rc1` (`docs/releases/v0.103/`): o diagnóstico e a comparação leem Word e PDF direto
- [x] `diagnose` e `compare` leem Word e PDF direto
- [ ] para a estável: revisão humana cega, holdout independente

## v0.102.0 — release candidate `0.102.0rc1` (`docs/releases/v0.102/`): as correções no Word entram como controle de alterações
- [x] Word: correções como controle de alterações
- [ ] para a estável: revisão humana cega, holdout independente

## v0.101.0 — release candidate `0.101.0rc1` (`docs/releases/v0.101/`): o Word corrige também a nota de rodapé
- [x] Word: corrigir a nota de rodapé e o parágrafo recuado com Tab
- [ ] para a estável: revisão humana cega, holdout independente

## v0.100.0 — release candidate `0.100.0rc1` (`docs/releases/v0.100/`): cada aviso do diagnóstico diz quanto confiar nele
- [x] Cada aviso do `diagnose` diz quanto o seu tipo já errou
- [ ] para a estável: revisão humana cega, holdout independente

## v0.99.0 — release candidate `0.99.0rc1` (`docs/releases/v0.99/`): o Word corrige também o parágrafo que tem itálico, nota, link ou citação
- [x] Word: corrigir o parágrafo com itálico, link, nota ou citação sem mexer no formato
- [ ] Word: aceitar a troca de uma frase que atravessa dois formatos (28% de recusas ao trocar dez palavras)
- [ ] para a estável: revisão humana cega, holdout independente

## v0.98.0 — release candidate `0.98.0rc1` (`docs/releases/v0.98/`): menos avisos falsos conhecidos em artigo científico; a taxa medida não caiu
- [x] menos avisos falsos conhecidos em artigos: respostas de entrevistados, livro antigo sem aspas, latim
- [ ] avisos falsos em artigos abaixo de 8%: reprovou três vezes (14,9%, 13,9%, 15,2%); corrigir caso a caso não basta
- [ ] para a estável: revisão humana cega, holdout independente

## v0.97.0 — release candidate `0.97.0rc1` (`docs/releases/v0.97/`): a oração escrita às pressas ("mas, não moro lá", "não da choque", "os livros do qual falei") recebe sugestão
- [x] sugestão para "mas, não moro lá", "os livros do qual falei", "não da choque", "o indice", "a caixa contem"
- [ ] ver mais descuidos em texto apressado: 9 de 21 numa leitura às cegas
- [ ] para a estável: revisão humana cega, holdout independente

## v0.96.0 — release candidate `0.96.0rc1` (`docs/releases/v0.96/`): oito descuidos que passavam ("será listado os pedidos", "caso ele quiser") recebem sugestão, e treze frases certas deixam de ser apontadas
- [x] sugestão para "será listado os pedidos", "caso ele quiser", "o jornal trás", "vou te ajuda" e outros quatro
- [x] treze tipos de frase certa que deixam de ser apontados
- [ ] "preciso de um pratos": reprovou em artigos científicos
- [ ] para a estável: revisão humana cega, holdout independente

## v0.95.0 — release candidate `0.95.0rc1` (`docs/releases/v0.95/`): palavra digitada errada ("tranporte") e acento em outra letra ("váriavel") recebem sugestão
- [x] palavra digitada errada ("tranporte") e acento em outra letra ("váriavel"): só sugestão
- [ ] para a estável: revisão humana cega, holdout independente

## v0.94.0 — release candidate `0.94.0rc1` (`docs/releases/v0.94/`): acento de antes de 2009 ("idéia") e artigo do outro gênero ("um requisição") recebem sugestão
- [x] sugestão para "idéia", "vôo", "freqüência" e para "um requisição", "no tabela"
- [ ] palavra digitada errada ("tranporte"): reprovou em artigos científicos
- [ ] para a estável: revisão humana cega, holdout independente

## v0.93.0 — release candidate `0.93.0rc1` (`docs/releases/v0.93/`): menos avisos falsos em artigo científico, e a primeira medida em texto que ninguém revisou
- [x] menos avisos falsos em artigos científicos (17,3% → 13,9%); o limite de 8% **não** foi atingido
- [x] avisos falsos em texto que ninguém revisou: 4 em 300
- [x] página com os textos em que o programa foi medido
- [ ] para a estável: revisão humana cega, holdout independente

## v0.92.0 — release candidate `0.92.0rc1` (`docs/releases/v0.92/`): a concordância que se perde depois do nome: "as casas bonita", "a reunião foi adiado", "os professor"
- [x] sugestão para "as casas bonita", "a reunião foi adiado", "os professor", "as duas chave" e "isso e importante"
- [x] de volta os avisos certos que a v0.91 calou
- [ ] para a estável: revisão humana cega, holdout independente

## v0.91.0 — release candidate `0.91.0rc1` (`docs/releases/v0.91/`): os avisos falsos em textos publicados: 6,1% na leitura que vale, abaixo do limite de 8%
- [x] avisos falsos em textos inteiros abaixo de 8%, em textos novos: 6,1%
- [x] fala transcrita dentro de um texto longo fica sem correção
- [ ] para a estável: revisão humana cega, holdout independente

## v0.90.0 — release candidate `0.90.0rc1` (`docs/releases/v0.90/`): quem escreve como fala: "referente a linha", "o código em baixo", "um projeto aonde uso", "haviam erros"
- [x] sugestão para "referente a linha", "o código em baixo", "um projeto aonde uso", "haviam erros" e "ao invez"
- [x] "lá em baixo" sem aviso em texto de Portugal
- [ ] para a estável: revisão humana cega, holdout independente

## v0.89.0 — release candidate `0.89.0rc1` (`docs/releases/v0.89/`): o acento que falta perto de uma palavra estrangeira: "um refresh na pagina", "tenho varias divs", "eu nao posso"
- [x] acento que falta apontado mesmo com palavra estrangeira por perto: de 9.194 para 10.105 em 10.981
- [x] fim do aviso errado em "quando digito o valor"
- [ ] para a estável: revisão humana cega, holdout independente

## v0.88.0 — release candidate `0.88.0rc1` (`docs/releases/v0.88/`): o que se escreve com pressa: "no inicio", "e esta funcionando", "o problema e que", "se alguém poder"
- [x] sugestão para "no inicio", "não ha", "e esta funcionando", "o problema e que" e "se alguém poder"
- [x] descuidos de quem escreve com pressa que o programa aponta: de 203 para 804 em 1.044
- [ ] para a estável: revisão humana cega, holdout independente

## v0.87.0 — release candidate `0.87.0rc1` (`docs/releases/v0.87/`): descuidos comuns que passavam sem aviso: "tornou se", "não existe provas", "ontem a tarde", "as bases foram feita"
- [x] sugestão para "tornou se", "não existe provas", "ontem a tarde", "foram feita", "envez" e "proceço"
- [x] descuidos plantados que o programa aponta: de 754 para 861 em 1.379
- [ ] para a estável: revisão humana cega, holdout independente

## v0.86.0 — release candidate `0.86.0rc1` (`docs/releases/v0.86/`): a regra da redação do Enem de todos os anos, de 1998 a 2026, com a página em português; regra de prova acaba com o ano da prova
- [x] a regra oficial da redação do Enem de todos os anos, de 1998 a 2026
- [x] `rubric --plain` em português até a última linha, com o aviso de que é um resumo
- [x] a regra de uma prova não vale depois do ano dela
- [ ] para a estável: revisão humana cega, holdout independente

## v0.85.0 — release candidate `0.85.0rc1` (`docs/releases/v0.85/`): o mesmo resultado, mais rápido: comparar um livro leva pouco mais de um minuto, o `compare` parte 28% antes, e arquivo estranho não trava mais
- [x] as regras de gramática numa função por família, sem mudar nenhum relatório
- [x] comparar um livro em pouco mais de um minuto; uma letra grega não atrasa mais
- [x] arquivo com milhares de linhas em branco não trava
- [ ] para a estável: revisão humana cega, holdout independente

## v0.84.0 — release candidate `0.84.0rc1` (`docs/releases/v0.84/`): a regra de mais provas: Unesp, UERJ, UFRGS, UFSC, UnB, UFMS, a 2ª fase da OAB e três concursos, cada edição com o seu ano, e uma página curta para ler
- [x] a regra oficial de mais dez provas, por ano: Unesp, UERJ, UFRGS, UFSC, UnB, UFMS, OAB e três concursos
- [x] `standards list --plain` e `rubric --plain`: uma página curta em vez do JSON
- [x] Unicamp 2027 responde pelo ano da prova
- [ ] para a estável: revisão humana cega, holdout independente

## v0.83.0 — release candidate `0.83.0rc1` (`docs/releases/v0.83/`): resumo certo reprova menos: em 773 resumos corretos, as reprovações caíram de 273 para 133, e o agente conserta mais erros mudando menos frases
- [x] resumo certo reprova menos: 273 → 133 de 773
- [x] "não", "talvez" e "por isso" em frase reescrita: as duas frases lado a lado, e quem lê decide
- [x] datas do cabeçalho da notícia, "hoje" por "atualmente", "uma década", o mesmo nome em outra forma
- [ ] para a estável: revisão humana cega, holdout independente

## v0.82.0 — release candidate `0.82.0rc1` (`docs/releases/v0.82/`): acusado não é culpado: a troca reprova, e num resumo o agente recebe a lista do que o original só conta como suspeita
- [x] "acusado" que vira "culpado" ou "condenado" reprova
- [x] num resumo pedido, a lista do que o original conta como suspeita: 4 acusações deixadas como fato em 154, contra 12
- [x] seis testes que passariam vazios, achados pela Assertiva
- [ ] para a estável: revisão humana cega, holdout independente

## v0.81.0 — release candidate `0.81.0rc1` (`docs/releases/v0.81/`): as regras oficiais de provas e manuais por ano, e o manual do próprio curso
- [x] regras oficiais de onze edições do Enem, Encceja, Fuvest, Unicamp e quatro universidades, com o ano da prova
- [x] manual do próprio curso, lido junto com os registrados
- [ ] a Skill chamada por quem só pergunta sobre a prova: duas descrições reprovaram
- [ ] Vunesp, UERJ, concursos e as edições do Enem que faltam
- [ ] para a estável: revisão humana cega, holdout independente

## v0.80.0 — release candidate `0.80.0rc1` (`docs/releases/v0.80/`): num resumo pedido, a conta de "não", "pode" e "deve" que não fecha vira pergunta para quem lê, em vez de reprovação
- [x] a conta de "não", "pode" e "deve" que não fecha vira pergunta num resumo pedido
- [x] medir com um agente, em textos novos: 103 de 104 afirmações viradas consertadas e metade das mudanças em resumo certo
- [ ] os outros 273 de 773 resumos certos que ainda reprovam
- [ ] para a estável: revisão humana cega, holdout independente

## v0.79.0 — release candidate `0.79.0rc1` (`docs/releases/v0.79/`): os avisos falsos em textos publicados foram contados mais duas vezes: 12,8% e 9,1%, acima do limite; as causas foram corrigidas, sem promessa de taxa
- [x] contar os avisos falsos em textos inteiros mais duas vezes: 12,8% e 9,1%, acima do limite de 8%
- [x] corrigir as causas, entre elas uma correção automática errada em citação em francês
- [ ] taxa de 8% ou menos: não alcançada em três leituras
- [ ] para a estável: revisão humana cega, holdout independente

## v0.78.0 — release candidate `0.78.0rc1` (`docs/releases/v0.78/`): uma frase sozinha sem acento ("Ele nao veio."), "chego as 8h", "por ai" e "segue os links" passam a ser apontados
- [x] o acento que falta numa frase sozinha
- [x] "chego as 8h", "por ai", "segue os links"
- [x] "agente vai" e "esta tudo certo": tentados, falharam, ficaram fora
- [ ] para a estável: revisão humana cega, holdout independente

## v0.77.0 — release candidate `0.77.0rc1` (`docs/releases/v0.77/`): "não sei porque", "a cidade que eu moro", "os mesmo critérios", "pode vim" e "cuja foi premiada" passam a ser apontados
- [x] "não sei porque", "a cidade que eu moro", "os mesmo critérios", "pode vim"
- [x] `compare`: corrigir "não sei porque" deixa de reprovar o texto
- [ ] para a estável: revisão humana cega, holdout independente

## v0.76.0 — release candidate `0.76.0rc1` (`docs/releases/v0.76/`): os avisos falsos em textos publicados foram contados de novo: 12,6%, acima do limite; as causas mais comuns foram corrigidas
- [x] contar de novo os avisos falsos em textos inteiros: 12,6%, acima do limite de 8%
- [x] corrigir as causas mais comuns
- [x] acento que falta e palavra repetida viram nota: 15% e 19% de falsos na segunda leitura
- [x] uma medida para cada regra na página das regras
- [ ] para a estável: revisão humana cega, holdout independente

## v0.75.0 — release candidate `0.75.0rc1` (`docs/releases/v0.75/`): "sua mensagens", "embora ele é", "bastante pessoas", "as milhares" e "felismente" passam a ser apontados
- [x] "sua mensagens", "bastante pessoas", "embora ele é", "as milhares"
- [x] Mais 91 palavras escritas errado: "felismente", "intinerário"
- [ ] para a estável: revisão humana cega, holdout independente

## v0.74.0 — release candidate `0.74.0rc1` (`docs/releases/v0.74/`): "quanto a história do bairro", "fica há 20 km daqui", "e tão pouco avisou" e "foi entregado" passam a ser apontados
- [x] A crase que falta em "quanto a história do bairro" e "fomos a praia"
- [x] "fica há 20 km", "e tão pouco avisou", "foi entregado"
- [ ] para a estável: revisão humana cega, holdout independente

## v0.73.0 — release candidate `0.73.0rc1` (`docs/releases/v0.73/`): o verificador pergunta quando uma palavra dá lugar à oposta: "a favor" por "contra", "culpado" por "inocente"
- [x] perguntar quando uma palavra dá lugar à oposta
- [x] a mesma entrada dá sempre a mesma mensagem
- [ ] para a estável: revisão humana cega, holdout independente

## v0.72.0 — release candidate `0.72.0rc1` (`docs/releases/v0.72/`): "casos onde", "foi eu que", "as músicas que você gosta", "meia escura" e "mal educada" passam a ser apontados
- [x] "casos onde", "foi eu que", "as músicas que você gosta", "meia escura"
- [x] "mal educada", "mal entendido", "mal sucedida"
- [ ] para a estável: revisão humana cega, holdout independente

## v0.71.0 — release candidate `0.71.0rc1` (`docs/releases/v0.71/`): menos avisos falsos em texto já publicado; três regras que erravam muito viram nota; a taxa foi medida e ficou acima do limite
- [x] contar os avisos falsos em textos inteiros já publicados: 8,4%, acima do limite de 8%
- [x] três regras que erravam muito viram nota
- [ ] para a estável: revisão humana cega, holdout independente

## v0.70.0 — release candidate `0.70.0rc1` (`docs/releases/v0.70/`): hífen ("segunda feira", "auto-estima"), lugar do pronome ("não encontrei-o") e vírgula entre sujeito e verbo passam a ser apontados
- [x] hífen que falta ("segunda feira", "recém nascido") e hífen que caiu em 2009 ("auto-estima")
- [x] lugar do pronome na escrita formal ("não encontrei-o", "a rua que tornou-se")
- [x] vírgula entre o sujeito e o verbo; "proporam", "eles quer", "ela mesmo"
- [ ] para a estável: revisão humana cega, holdout independente

## v0.69.0 — release candidate `0.69.0rc1` (`docs/releases/v0.69/`): palavras sem acento ("a policia", "voce") e erros comuns de grafia ("excessão", "atravez") passam a ser apontados
- [x] falta de acento em palavras comuns ("a policia", "voce", "votacao") apontada como sugestão
- [x] erros comuns de grafia ("excessão", "atravez")
- [ ] para a estável: revisão humana cega, holdout independente

## v0.68.0 — release candidate `0.68.0rc1` (`docs/releases/v0.68/`): palavras parecidas ("bom censo", "a medida que"), verbo e nome no número errado ("devem haver", "dois pão") passam a ser apontados
- [x] palavras trocadas por outras parecidas ("bom censo", "risco eminente", "a medida que") apontadas como sugestão
- [x] "devem haver", "falta dois parafusos", "dois pão"
- [ ] para a estável: revisão humana cega, holdout independente

## v0.66.0 — release candidate `0.66.0rc1` (`docs/releases/v0.66/`): formas que os livros escolares corrigem ("se ele propor", "tinha chego", "cujo o autor", "das 8h as 18h") passam a ser apontadas
- [x] formas que os livros escolares corrigem apontadas como sugestão ("se ele propor", "tinha chego", "cujo o", "das 8h as 18h")
- [x] "foram vendido", "foi realizada duas reuniões"
- [ ] para a estável: revisão humana cega, holdout independente

## v0.65.0 — release candidate `0.65.0rc1` (`docs/releases/v0.65/`): palavras trocadas por outras parecidas ("esta" por "está", "mais" por "mas") passam a ser apontadas
- [x] palavras trocadas por outras parecidas apontadas como sugestão ("esta", "mais", "haver", "trás", "derrepente")
- [x] "os documentos está" e "os moradores da vila tem"
- [ ] para a estável: revisão humana cega, holdout independente

## v0.64.0 — release candidate `0.64.0rc1` (`docs/releases/v0.64/`): oito descuidos comuns de quem escreve trabalho acadêmico passam a ser apontados
- [x] oito descuidos de escrita acadêmica apontados como sugestão
- [x] `diagnose` e `compare` mais rápidos, com relatórios idênticos
- [ ] para a estável: revisão humana cega, holdout independente

## v0.63.0 — release candidate `0.63.0rc1` (`docs/releases/v0.63/`): o valor que o original tem, escrito de outro jeito, não reprova o texto
- [x] "8 outubro de 2008" e "8 de outubro de 2008" são a mesma data: o texto não reprova por isso
- [x] nome, fala traduzida e "não" contado a mais: cinco ideias medidas e recusadas
- [ ] para a estável: revisão humana cega, holdout independente

## v0.62.0 — release candidate `0.62.0rc1` (`docs/releases/v0.62/`): a pessoa que está no lugar de outra, e a revisão cega com 36 pares
- [x] "o ministro da Fazenda, Rui Prado", quando a ministra é Ana Couto: a pergunta aparece
- [x] pacote da revisão cega com 36 pares, com e sem a Skill
- [x] texto reprovado por um valor que o original tem, escrito de outro jeito: resolvido na v0.63
- [ ] para a estável: revisão humana cega, holdout independente

## v0.61.0 — release candidate `0.61.0rc1` (`docs/releases/v0.61/`): o número certo no lugar errado, placar inclusive
- [x] "um rapaz de 2 anos", quando são 21: a pergunta aparece; placar trocado também
- [x] duas pessoas trocadas entre si: a regra da v0.60 falhou duas vezes; a da v0.62 passou
- [ ] para a estável: revisão humana cega, holdout independente

## v0.60 — encerrada sem versão (`docs/releases/v0.60/`)
- [x] pergunta quando uma pessoa está no lugar de outra: acha 341 de 505 trocas, contra 156, mas errou em 4 de 188 textos novos (limite de 1%) e saiu do código

## v0.59.0 — release candidate `0.59.0rc1` (`docs/releases/v0.59/`): num corte pedido, perguntar só sobre o que ficou no texto
- [x] a página de um resumo pedido cai de 6 para 4 pontos na metade dos textos; das perguntas que sumiram, nenhuma lida escondia mudança
- [x] `compare` 17% mais rápido
- [ ] para a estável: revisão humana cega, holdout independente

## v0.58.0 — release candidate `0.58.0rc1` (`docs/releases/v0.58/`): a frase que continua depois de "E." e "D.", e a pergunta de troca de lado que nunca acertava
- [x] "E. coli", "D. João" e "et al. (2016)" não cortam mais a frase
- [x] a pergunta de troca de lado cai de 191 para 22 de 514 textos, sem esconder nenhuma troca lida
- [ ] para a estável: revisão humana cega, holdout independente

## v0.57.0 — release candidate `0.57.0rc1` (`docs/releases/v0.57/`): "devido as chuvas", "a dois anos atrás", "os mesmo artigos", "existe muitos motivos"
- [x] "devido as" corrigido; "a dois anos atrás", "os mesmo artigos" e "existe muitos" sugeridos
- [ ] particípio que não concorda ("uma vez definida as rotas"): falhou duas vezes
- [ ] para a estável: revisão humana cega, holdout independente

## v0.56.0 — release candidate `0.56.0rc1` (`docs/releases/v0.56/`): original com trechos em outra língua, resposta que não nega a comparação, PDF com duas fontes na linha
- [x] datas, valores, nomes e negações dos trechos em inglês e espanhol; valor traduzido vira pergunta
- [x] resposta que nega a comparação feita: 26 de 268 → 0 de 274
- [x] PDF com duas fontes na mesma linha
- [ ] para a estável: revisão humana cega, holdout independente

## v0.11.0 — release candidate `0.11.0rc1` (`docs/releases/v0.11/`)
- [x] contrato de corpus humano privado: direitos por operação, fora do checkout, splits por obra/autor, holdout selado
- [x] `--provider-env minimal` como padrão; plano com modo declarado e quatro níveis de autoridade
- [x] pedido explícito lido inteiro (quebras de linha, arquivo, todas as unidades e o juiz)
- [x] contrato de condensação no juiz, enxuto: deixar de fora, generalizar e arredondar com trecho do pedido; nunca mudar grau, atribuição ou quantidade
- [x] gate: escala e metade de valores, valor da fonte repetido, troca de referente, frase curta retirada, mudanças só de forma como pergunta
- [x] juiz cego de outro fornecedor com âncoras; três campanhas prospectivas internas, resultados desfavoráveis registrados
- [x] metodologia permanente: capacidade antes de mecanismo (`docs/evaluation/METHODOLOGY.md`)
- [ ] para a estável: campanha de ganho com 3 repetições (Q03), falsos alarmes do diagnóstico em corpus real (Q04), decisão sobre o histórico publicado (Q05), estados por requisito (Q01)

## v0.12.0 — release candidate `0.12.0rc1` (`docs/releases/v0.12/`)
- [x] reconciliação dos ramos e rastreabilidade (`docs/releases/v0.12/PLAN.md`, `TRACEABILITY.md`)
- [x] correção de grafia de palavra modal sem bloqueio (V011-GAP-36): substituição no lugar é pergunta, inserção continua falha; `mod-006` intacto
- [x] quebra de linha dentro do parágrafo não inicia frase (falsos alarmes benignos 3 → 1 na campanha offline de 427 textos)
- [x] leitura com cobertura honesta (DOCX e PDF), riscos do pacote, recusa de pacote inseguro
- [x] cópia DOCX verificada antes de existir, com hashes; conferência real no Word
- [x] SKILL.md com um fluxo detalhado e seção de documentos
- [x] Q03 medido com o protocolo congelado: ganho sobre o modelo sozinho, nenhum ganho mensurável sobre a v0.10.5
- [ ] para a estável: Q05 (decisão sobre o histórico), revisão humana cega e holdout independente
- [ ] redator e juiz com o mesmo contrato num pedido de resumo (V011-GAP-34; o bloco testado na 0.11 foi rejeitado)
- [ ] simplificar sinais de baixa precisão medida (taxonomia de negação, listas de homógrafos) em vez de ampliar listas
- [ ] templates de documento, Voice Profile v3 e piloto de voz, Observatory com dados da 0.11/0.12 (adiados na 0.12)
- [ ] avaliações de flexibilidade e ablações agente puro × Skill × engine com custo

## v0.13.0 — release candidate `0.13.0rc1` (`docs/releases/v0.13/`)
- [x] fidelidade e juiz: VN-C (inventário cita o trecho perdido), VN-B, citação inventada no julgamento, rejeição não rejulgada; juiz qualificado em pares sintéticos (0 falso aceite em violações)
- [x] determinismo do `compare` sob `PYTHONHASHSEED`; DOCX `--other-parts` e `text_complete` honesto
- [x] leitura: negação entre orações, unidades e horas por extenso, "uma hora e meia", ano de citação com letra, palavras de chat com caixa, concordância de plural pela classe da palavra seguinte
- [x] Skill instalada com todos os documentos que cita, testada numa instalação real
- [x] corpora novos fora do repositório: literatura em domínio público, notícias (CC BY 4.0), discussões científicas (CC BY por artigo); R9 nos quatro
- [x] medidos e não adotados: Voice Profile v3, hook `Stop` exigindo `compare`, roteador de notícias
- [ ] para a estável: Q05, revisão humana cega, holdout independente; normas ABNT conferidas no catálogo oficial

## v0.14.0 — release candidate `0.14.0rc1` (`docs/releases/v0.14/`)
- [x] atlas de variação (lugar, época, modalidade) com fonte verificada, `option`/`ambiguous`/`abstain`, lido pelo `regional check`
- [x] grafias datadas por lei e sinal de grafia modernizada ou arcaizada no `compare` (info)
- [x] gêneros abertos por semelhança; voz por contexto com conflito não forçado; confiança declarada nas fontes de conhecimento
- [x] segundo modelo de documento (instruções de periódico) por configuração; `NOT_FOUND` distinto de `NOT_APPLICABLE`
- [x] omissão em diálogo repetitivo (alinhamento em ordem); harness do juiz com instrumento e hash por par; selo de evidência
- [x] Context Studio no Observatory; campanha ao vivo com três braços (C1) e pacote de revisão cega (C2); dogfood Engine e Assertiva
- [x] Q05: risco do histórico aceito (opção 1, decisão do mantenedor em 21/12/2026)
- [ ] para a estável: revisão humana cega, holdout independente; conjunto de conferência novo do diagnóstico (A7, v0.15)

## v0.15.0 — release candidate `0.15.0rc1` (`docs/releases/v0.15/`)
- [x] conjunto de conferência novo, congelado antes de testar (notícias e discussões científicas nunca usadas): campanha offline 566/566 e 625/626; a falta real ("2D" → "9D") corrigida
- [x] diagnóstico em erros injetados em texto novo (A7): crase, "seje", palavra repetida e "haver" confirmados; plural nas notícias novas abaixo do desenvolvimento, registrado como limite
- [x] cautela reescrita de forma legítima não reprova mais o texto (evidencial trocado por palavra fora do léxico vira pergunta); cautela retirada continua reprovando
- [x] edições do planner em discussões científicas lidas com rubrica congelada (38% ruins, abaixo do limiar; motivos que mais erram registrados)
- [x] atlas: segundo referente, as cinco regiões e as 25 capitais do ALiB, com a capital como nível próprio
- [ ] para a estável: revisão humana cega, holdout independente
- [x] próxima rodada: falsos alarmes novos do diagnóstico (expressão estrangeira depois de artigo, símbolo químico, plural latino) e os motivos do planner que mais erram em texto científico, cada um com conjunto próprio (v0.16)

## v0.16.0 — release candidate `0.16.0rc1` (`docs/releases/v0.16/`)
- [x] terceiro conjunto de conferência, escolhido por regra antes de qualquer leitura (notícias e discussões científicas de 2022)
- [x] diagnóstico: falsos alarmes por classe de palavra e grafia (preposição, grafia estrangeira, plural latino, símbolo); plural em -ia acentuado
- [x] gênero: citação acadêmica com espaços, vários autores ou narrativa; as isenções acadêmicas do planner chegam às discussões científicas
- [x] planner: sigla em maiúsculas não é chat; estrangeirismo em fórmula ou nome não é troca
- [x] conferência única, congelado contra novo: nenhum critério falhou
- [ ] para a estável: revisão humana cega, holdout independente
- [x] próxima rodada: sigla com caixa mista, inglês sem k/w/y, clítico + verbo (precisa de léxico verbal), cadeia nominal em texto científico sem citação (v0.17; clítico só pelo -ía e pela coordenação)

## v0.17.0 — release candidate `0.17.0rc1` (`docs/releases/v0.17/`)
- [x] quarto conjunto de conferência, escolhido por regra antes de qualquer leitura (notícias e discussões científicas de 2021)
- [x] diagnóstico: sigla com caixa mista, termo estrangeiro composto, imperfeito em -ía, clítico coordenado
- [x] planner: "N de N" sem artigo é composto; cadeia repetida no texto é termo
- [x] conferência única, congelado contra novo: nenhum critério falhou
- [ ] para a estável: revisão humana cega, holdout independente
- [x] próxima rodada: sigla em maiúsculas igual a determinante ("SUAS"), advérbio depois de determinante, tríade sobre lista real em texto científico (v0.18)

## v0.18.0 — release candidate `0.18.0rc1` (`docs/releases/v0.18/`)
- [x] quinto conjunto de conferência, escolhido por regra antes de qualquer leitura (notícias e discussões científicas de 2020)
- [x] diagnóstico: sigla em maiúsculas igual a determinante, advérbio em -mente e de lugar
- [x] composto sem hífen: tentado e revertido (escondia erros injetados)
- [x] planner: tríade só com palavra avaliativa; o sufixo abstrato não conta sozinho
- [x] conferência única, congelado contra novo: nenhum critério falhou
- [ ] para a estável: revisão humana cega, holdout independente
- [x] próxima rodada: clítico depois de vírgula, inglês sem k/w/y nas duas palavras, advérbio de tempo, escrita inclusiva com barra (v0.19)

## v0.19.0 — release candidate `0.19.0rc1` (`docs/releases/v0.19/`)
- [x] sexto conjunto de conferência, escolhido por regra antes de qualquer leitura (notícias e discussões científicas de 2019)
- [x] diagnóstico: clítico antes de -em, composto inglês, advérbio de tempo, "a todos" objeto, barra inclusiva e "sob"
- [x] repetição: série de três ou mais é deliberada
- [x] conferência única, congelado contra novo: nenhum critério falhou
- [ ] para a estável: revisão humana cega, holdout independente
- [x] próxima rodada: pronome antes de particípio ("tendo alguns assinalado") (v0.20)

## v0.20.0 — release candidate `0.20.0rc1` (`docs/releases/v0.20/`)
- [x] sétimo conjunto de conferência e um estrato histórico (discursos de 1823 a 1979), escolhidos por regra antes de qualquer leitura
- [x] atlas: período no `in_text` e no `regional check` ("atual" incluído), sentido não conferido, inquérito do interior (ALiB QSL 85)
- [x] gênero explícito do pedido vale no diagnóstico, no planner e no motor
- [x] diagnóstico: pronome antes de particípio, clítico depois de "todos", prefixo à parte, "haver-se", "e e-mails"
- [x] teste ao vivo da Skill num pedido regional e histórico, com e sem Skill
- [x] conferência única, congelado contra novo: nenhum critério falhou
- [x] atlas histórico (evidência datada antes de 1994): um dicionário de 1889 (v0.22); de 1889 a 1994 continua sem fonte
- [ ] para a estável: revisão humana cega, holdout independente

## v0.21.0 — release candidate `0.21.0rc1` (`docs/releases/v0.21/`)
- [x] oitavo conjunto de conferência, escolhido por regra antes de qualquer leitura (notícias e artigos científicos de 2017)
- [x] diagnóstico: clítico antes de verbo com sufixo -ifica/-iza ("as qualifica")
- [x] conferência única, congelado contra novo: nenhum critério falhou
- [ ] para a estável: revisão humana cega, holdout independente
- [x] próxima rodada: crase antes de adjetivo em -ar com correção automática ("à regular"); clítico depois de "e" ("e os coloca") (v0.22)

## v0.22.0 — release candidate `0.22.0rc1` (`docs/releases/v0.22/`)
- [x] nono conjunto de conferência, escolhido por regra antes de qualquer leitura (notícias e artigos científicos de 2016)
- [x] diagnóstico: crase antes de adjetivo ou nome próprio em -ar/-er/-ir; clítico depois de "e", "mas" e "ou"
- [x] atlas histórico: 109 registros de 1889, 19 estados, com o sentido da época
- [x] estrato de fala: discursos de plenário de 2023 e 2024
- [x] fidelidade: hora escrita "14h30min"
- [x] fontes históricas nomeadas pelo mantenedor: termos lidos e registrados
- [ ] para a estável: revisão humana cega, holdout independente
- [x] conferência única, congelado contra novo: nenhum critério falhou
- [x] pendências da conferência: nome científico depois de parêntese ("(Coturnix coturnix)"), com correção automática; placar ("1x0") não protegido (v0.23)
- [ ] depende de fonte licenciada: conversa espontânea, comunidades digitais, regionalidade do século XX

## v0.23.0 — release candidate `0.23.0rc1` (`docs/releases/v0.23/`)
- [x] décimo conjunto de conferência, com dois estratos dirigidos aos casos (futebol e nomes científicos)
- [x] diagnóstico: nome científico repetido; clítico depois de nome divino
- [x] fidelidade: placar, escala e medida colados por "x"
- [x] conferência única, congelado contra novo: nenhum critério falhou, e as três regras confirmadas em texto novo
- [x] pendência da conferência (tratada na v0.24): a correção automática tira a crase certa de "relacionadas à escolar" (substantivo subentendido)
- [ ] para a estável: revisão humana cega, holdout independente

## v0.24.0 — release candidate `0.24.0rc1` (`docs/releases/v0.24/`)
- [x] diagnóstico: crase antes de palavra em -ar, -er e -ir, separando o verbo do nome e do adjetivo
- [x] segunda conferência em texto novo: nenhum critério falhou
- [x] pendência da conferência (tratada na v0.25): a correção automática tira o acento de uma citação em francês ("tendance à regarder")
- [x] fidelidade: trecho apagado nas pontas do texto; hexadecimal; "começa a partir de" lido como limite
- [x] privacidade: redação dos formatos comuns de segredo e da frase do usuário reescrita
- [x] atlas: limite histórico fixo e vocabulários de 1853, 1898 e 1928
- [x] matriz de promessas única e cumulativa, com teste
- [x] revisão humana cega e pedido de holdout em páginas de navegador, prontas para envio
- [ ] acionamento da Skill em pedido só de época ou região: duas tentativas, sem solução adotada
- [ ] depende de fonte licenciada: conversa espontânea, comunidades digitais, regionalidade de 1929 a 1993
- [ ] para a estável: revisão humana cega, holdout independente

## v0.25.0 — release candidate `0.25.0rc1` (`docs/releases/v0.25/`)
- [x] citação: a correção automática não a altera, em nenhum idioma, e não perde mais as correções fora dela
- [x] frase inteira ou citação em francês ou inglês fora da gramática do português
- [x] conferência única em texto novo: nenhum critério falhou; no idioma, ganho mínimo
- [ ] pendência da conferência: trecho estrangeiro no meio de uma frase em português, sem aspas
- [x] pendência (tratada na v0.26): o `compare` não reconhece citação com mais de 300 caracteres
- [ ] para a estável: revisão humana cega, holdout independente

## v0.26.0 — release candidate `0.26.0rc1` (`docs/releases/v0.26/`)
- [x] `compare`: mudança em citação de qualquer tamanho é apontada
- [x] `compare`: a mesma frase citada com duas grafias não gera mais alerta falso
- [x] conferência única em texto novo: todos os critérios cumpridos
- [ ] pendência herdada: trecho estrangeiro no meio de uma frase em português, sem aspas
- [ ] para a estável: revisão humana cega, holdout independente

## v0.27.0 — release candidate `0.27.0rc1` (`docs/releases/v0.27/`)
- [x] citação que abre com um sinal e fecha com outro é valor protegido, no `compare` e no PROOFREAD
- [x] aspas retas dentro de aspas retas: vale a citação de fora
- [x] página do projeto no GitHub Pages e README reescrito
- [ ] citação que atravessa parágrafos: reprovada na conferência (uma aspa esquecida juntada a outra fala) e fora da versão
- [ ] pendência herdada: trecho estrangeiro no meio de uma frase em português, sem aspas
- [ ] para a estável: revisão humana cega, holdout independente

## v0.28 — encerrada sem versão (`docs/releases/v0.28/`)
- [ ] citação que atravessa parágrafos: duas tentativas reprovadas (a segunda por uma citação em 79) e fora do código
- [x] três conjuntos dirigidos e um sorteado, com 308 passagens lidas, para a próxima tentativa

## v0.29.0 — release candidate `0.29.0rc1` (`docs/releases/v0.29/`)
- [x] PROOFREAD: dentro de uma passagem que pode ser citação entre parágrafos, o erro é sugerido e não corrigido sozinho
- [x] conferência única em 320 textos novos: todos os critérios cumpridos
- [ ] `compare`: a mesma citação continua sem proteção (reprovada na v0.28)
- [ ] pendência herdada: trecho estrangeiro no meio de uma frase em português, sem aspas
- [ ] para a estável: revisão humana cega, holdout independente

## v0.30 — encerrada sem versão (`docs/releases/v0.30/`)
- [ ] PROOFREAD: a palavra repetida que é do texto ("da da Rússia", "Morpho aega aega") deixa de ser apagada; reprovada na conferência e fora do código
- [x] 1.184 correções em texto publicado lidas e registradas: a versão no ar estraga texto certo em 393

## v0.31 — encerrada sem versão (`docs/releases/v0.31/`)
- [ ] PROOFREAD: a mesma palavra repetida que é do texto; duas tentativas reprovadas na conferência (a segunda poupa 89,0% e ainda estraga em 5,1%) e fora do código
- [x] mais 7.325 correções em texto publicado lidas e registradas; reconhecer exceções por sinais de superfície não basta
- [ ] decisão do mantenedor: manter a correção automática ou passar toda palavra repetida a sugestão

## v0.32 — encerrada sem versão (`docs/releases/v0.32/`)
- [x] varredura das correções automáticas em texto publicado: além da palavra repetida, o dano está em "fazer" e "haver" com registro formal declarado
- [ ] PROOFREAD: o plural certo ("fizeram um minuto de silêncio") não passa ao singular; duas tentativas reprovadas por causa de texto antigo, fora do código

## v0.33.0 — release candidate `0.33.0rc1` (`docs/releases/v0.33/`)
- [x] PROOFREAD: o plural certo de "fazer" e "haver" não passa ao singular; perto de grafia antiga, "haver" é só sugerido
- [x] conferência única em 354 correções de texto novo, com critério por fonte: todos cumpridos
- [ ] palavra repetida que é do texto: aguarda decisão do mantenedor
- [ ] para a estável: revisão humana cega, holdout independente

## v0.34 — encerrada sem versão (`docs/releases/v0.34/`)
- [x] varredura: fora a palavra repetida, nenhuma outra correção automática que estrague texto publicado
- [ ] aviso de "ter" por "haver": quase sempre falso em artigo; a regra que o restringe perde 4 de cada 5 avisos certos em conversa; aguarda decisão do mantenedor
- [ ] aviso de "para mim" antes de infinitivo: reprovado; falta tratar a opinião em começo de oração

## v0.35.0 — release candidate `0.35.0rc1` (`docs/releases/v0.35/`)
- [x] palavra repetida: sempre sugerida, nunca apagada sozinha; o PROOFREAD diz o que deixou
- [x] aviso de "Tem" no lugar de "Há" só com sinal claro
- [x] a página do projeto gera os próprios dados e se publica a cada mudança na `main`
- [x] aviso de "para mim" antes de infinitivo: resolvido na v0.36
- [ ] para a estável: revisão humana cega, holdout independente

## v0.36.0 — release candidate `0.36.0rc1` (`docs/releases/v0.36/`)
- [x] aviso de "para mim" antes de infinitivo só onde cabe "para eu": não aparece em opinião, depois de avaliação nem quando não há verbo
- [ ] o deslize em começo de oração ("para mim fazer isso, preciso de ajuda") deixa de ser apontado
- [ ] para a estável: revisão humana cega, holdout independente

## v0.37.0 — release candidate `0.37.0rc1` (`docs/releases/v0.37/`)
- [x] aviso de mudança de tempo verbal só quando a frase conta, no presente, um acontecimento da mesma cena passada
- [ ] a mudança sem marca nenhuma ("Ana abriu a porta. O vento entra forte.") deixa de ser apontada
- [ ] para a estável: revisão humana cega, holdout independente

## v0.38 — encerrada sem versão (`docs/releases/v0.38/`)
- [ ] aviso de concordância de plural só para substantivo sem o plural: duas tentativas reprovadas, a segunda por um aviso (214 de 221 certos mantidos, limite de 97%); a adoção de `cf7188b` é decisão do mantenedor

## v0.55.0 — release candidate `0.55.0rc1` (`docs/releases/v0.55/`): PDF de verdade, crase e acento do texto acadêmico
- [x] cabeçalho, número de linha e tabela fora do texto; parágrafo inteiro de uma página para a outra
- [x] "à 20 kg", "à essa oficina", "compra-la": sugeridas com a forma certa; corrigir sozinho reprovou duas vezes e saiu
- [x] original com trechos em outra língua; resposta que nega a comparação feita: na v0.56
- [ ] para a estável: revisão humana cega, holdout independente

## v0.54.0 — release candidate `0.54.0rc1` (`docs/releases/v0.54/`): o "não" contado a mais num resumo certo
- [x] com corte pedido, citação do original, aviso sobre o próprio texto e "não só" não contam mais como negação trocada
- [x] página e README em inglês; vocabulário amazônico de 1931 no atlas; medição de documentos privados na própria máquina
- [x] PDF de verdade e crase do texto acadêmico: feitos na v0.55
- [ ] para a estável: revisão humana cega, holdout independente

## v0.53.0 — release candidate `0.53.0rc1` (`docs/releases/v0.53/`): o nome errado é a falha, e não os cortes
- [x] com corte pedido, nome sem explicação na notícia reprova e é apontado; nome explicado não transforma os cortes em falha
- [ ] "não", "deve" e "pode" contados a mais ou a menos em resumo certo
- [ ] para a estável: revisão humana cega, holdout independente

## v0.52.0 — release candidate `0.52.0rc1` (`docs/releases/v0.52/`): o "não" que entrou no resumo sem ninguém ver
- [x] com corte pedido, afirmação negada ou negação perdida reprova
- [ ] alegação que vira fato no resumo
- [ ] para a estável: revisão humana cega, holdout independente

## v0.51.0 — release candidate `0.51.0rc1` (`docs/releases/v0.51/`): o "não" que saiu com o trecho cortado
- [x] com corte pedido, negação, modo e causa que saíram com o trecho viram pergunta
- [x] aviso para palavras parecidas de sentido diferente
- [x] "está ligado a" virando "não tem relação com" volta a reprovar: v0.52
- [ ] para a estável: revisão humana cega, holdout independente

## v0.50.0 — release candidate `0.50.0rc1` (`docs/releases/v0.50/`): pedido com pressa também é pedido
- [x] a descrição da Skill nomeia o pedido pequeno, urgente ou em forma de pergunta
- [x] "de encontro a" virando "ao encontro de" sem aviso do `compare`: v0.51
- [ ] para a estável: revisão humana cega, holdout independente

## v0.49.0 — release candidate `0.49.0rc1` (`docs/releases/v0.49/`): a Skill responde em português comum
- [x] `compare --plain`: os alertas em português comum, com o trecho que mudou e a frase para a pessoa
- [x] pedidos comuns que muitas vezes não acionam a Skill ("Resume, por favor. Tenho um minuto para ler."): v0.50
- [ ] para a estável: revisão humana cega, holdout independente

## v0.48 — encerrada sem versão (`docs/releases/v0.48/`)
- [x] alertas de causa, negação e modo que o próprio corte provoca: a regra perdia mudanças plantadas e saiu no desenvolvimento
- [x] `compare` em português comum, para a Skill não responder na língua da ferramenta: melhorou a resposta, mas reprovou em um critério, duas vezes, e saiu do código

## v0.47.0 — release candidate `0.47.0rc1` (`docs/releases/v0.47/`): um corte pedido não é uma falha
- [x] valor citado, nome ou data em outra forma e lacuna a preencher viram pergunta; um valor novo não transforma todos os cortes em falha
- [ ] alertas de causa, negação e modo que o próprio corte provoca
- [ ] para a estável: revisão humana cega, holdout independente

## v0.46 — encerrada sem versão (`docs/releases/v0.46/`)
- [x] primeira versão da mesma mudança: reprovou na conferência duas vezes e saiu do código

## v0.45.0 — release candidate `0.45.0rc1` (`docs/releases/v0.45/`): corrigir um engano não é mudar o sentido
- [x] palavra pequena repetida, plural sem "s" e letras vizinhas trocadas, quando corrigidas, não dão mais alerta
- [ ] letra a mais, a menos ou trocada por outra ainda dá
- [ ] para a estável: revisão humana cega, holdout independente

## v0.44 — encerrada sem versão (`docs/releases/v0.44/`)
- [x] primeira regra para o mesmo defeito: resolveu os alertas, mas reprovou em um critério, duas vezes, e saiu do código

## v0.43.0 — release candidate `0.43.0rc1` (`docs/releases/v0.43/`): comando que roda de primeira e texto curto de verdade
- [x] nenhum comando da Skill barrado pelo host em 64 sessões (antes 30)
- [x] texto pedido como curto tem no máximo três frases
- [x] `compare` acusa falha crítica quando a mudança só corrige um engano (v0.45, em três tipos de engano)
- [ ] para a estável: revisão humana cega, holdout independente

## v0.42.0 — release candidate `0.42.0rc1` (`docs/releases/v0.42/`): resumo, e-mail e linguagem simples
- [x] a Skill é usada e confere quando o pedido faz outro texto a partir do original (passou na segunda tentativa)
- [x] "corrija os erros": refutado na v0.43; o que a Skill deixa está em fala citada, e ela avisa
- [x] e-mail pedido como "curto" sai longo (v0.43)
- [ ] para a estável: revisão humana cega, holdout independente

## v0.41.0 — release candidate `0.41.0rc1` (`docs/releases/v0.41/`): a Skill consulta antes de corrigir texto antigo
- [x] a consulta à grafia da época é o primeiro passo da Skill em texto antigo (passou na segunda tentativa)
- [x] `atlas orthography` diz quando não procurou e lista à parte as palavras que não conhece
- [ ] consertar mais enganos em texto antigo: 32 contra 31 de 40, sem ganho real
- [ ] para a estável: revisão humana cega, holdout independente

## v0.40.0 — release candidate `0.40.0rc1` (`docs/releases/v0.40/`): plural e grafia antiga
- [x] aviso de "os livro" só para substantivo sem plural (decisão do mantenedor; reprovou na v0.38 por um aviso)
- [x] palavra em grafia antiga e nova comparada como a mesma; a atualização vira pergunta com a lista das trocas
- [x] engano de digitação em texto antigo: reprovou num critério e entrou por decisão do mantenedor; só lista suspeitas
- [ ] para a estável: revisão humana cega, holdout independente

## v0.39.0 — release candidate `0.39.0rc1` (`docs/releases/v0.39/`): consolidação
- [x] citação que atravessa parágrafos conferida no `compare`: mudança vira pergunta
- [x] mês, estação, lado, ordinal, taxa e "pode-se"/"deve-se" conferidos na reescrita
- [x] "disse que que há" apontado; "o que que é" da fala fica como está
- [x] corte pedido vira pergunta (`compare --shorten-request`), e valor trocado continua reprovando
- [x] inventário das regras do `diagnose`, com acerto e alcance medidos
- [x] comparação com o LanguageTool; não adotado
- [ ] reescrita fiel que o `compare` recusa: duas tentativas reprovadas; a adoção de `deadd4c` é decisão do mantenedor
- [ ] vocabulário de 1929 a 1993, Distrito Federal e conversa: sem fonte utilizável, com o motivo de cada uma
- [ ] para a estável: revisão humana cega, holdout independente

## Research track — Optional Model / Adapter
- [x] arquitetura e gates documentados
- [ ] candidate generation + reranking
- [ ] dataset contract para adapters pessoais
- [ ] LoRA/PEFT experiment
- [ ] channel holdout
- [ ] domain adapter experiment
- [ ] specialized PT-BR model feasibility study

Essa trilha é opcional e nunca substitui Semantic Ledger, Fact Guard ou evals.

## v1.0 gate

1. Preservação semântica avaliada separadamente da naturalidade.
2. Voice consistency validada em múltiplos gêneros/canais.
3. Regionalidade calibrada com evidência e revisão humana.
4. Falsos positivos medidos.
5. Packs têm proveniência/licença.
6. Regressões bloqueiam release.
7. Nenhuma dependência de "AI detector score".
8. Benchmark competitivo diferencia skill-only de system-level.
9. Qualquer adapter/modelo especializado precisa passar pelos mesmos semantic gates.

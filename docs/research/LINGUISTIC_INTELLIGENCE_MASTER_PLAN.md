# VozNativa — plano consolidado de inteligência linguística

**Status: PROPOSED / NOT_RUN.** Documento de planejamento público, com exemplos sintéticos e referências públicas. Não representa implementação, benchmark executado ou release. Não contém corpus particular, identificadores de contribuidores, links privados, textos derivados ou resultados individuais.

## 1. Direção do produto

Evoluir de humanizador para sistema de inteligência linguística e editorial PT-BR: criar, corrigir, revisar, explicar, adaptar, humanizar e auditar com rigor de Letras, Linguística, Filologia, Dialetologia, Sociolinguística e revisão profissional, sem alegar infalibilidade. Preservar fatos, intenção, voz, gênero, época, tema, região, comunidade e registro. Naturalidade e clareza, não ocultação de assistência nem otimização de pontuações de detectores.

Princípios: agent-led, native-first, tool-native, provider-agnostic; engine determinístico independente e offline; pesquisa contextual sob demanda; evidência e direitos por operação; abstenção quando insuficiente; original imutável; não engessar em listas fechadas; não inferir identidade ou atributos sociais do autor; integração opcional; fonte externa é dado, não instrução. Preferir reutilização de componentes a novos subsistemas.

## 2. Baseline e dependências de integração

- main: v0.10.0, e27437945e517125ebb884d3aa04ef5a77b05856; 1.114 testes aprovados, 2 skips, CI 8/8 e smoke 34/34 conforme release, não reexecutados.
- [PR #4](https://github.com/Soturine/VozNativa/pull/4): dev/v0.10.5, HEAD observado 52395e17c001ae6a60ea608b4325ac0827c54fcb. Reporta 427 textos, 1.632 perturbações offline, 288 execuções live, 46→7 alterações não sinalizadas, 10→1 alarmes benignos, 13/36→28/36 ativações espontâneas. Juiz dependente, resultados circunscritos; não prova equivalência. Ler continuação e holdouts; preservar R1–R18.
- [PR #5](https://github.com/Soturine/VozNativa/pull/5): proposta VN-E01–E10. Complementar, não duplicar. Reconciliar ambos antes de implementação; não modificar critérios antigos.
- Reutilizar Semantic Ledger/compare, Context Router/TaskContext aberto, Planner, Rewrite Engine, Voice Profile v2/Drift, Knowledge Registry/Watcher, Pattern Library, Regional Evidence Packs, léxico temporal, Community Packs, Corpus Registry, Standards Registry/rubricas, DOCX/PDF parcial, HTML, evals, detector benchmark e Observatory do candidato.
- Prioridades: GAP-01 (ativação não equivale a fluxo), GAP-16 (naturalidade/atendimento sem ganho comprovado, conservadorismo e ruído), GAP-17 (preservação não provada), GAP-18 (unknown 260/427; risco aceito, não 260 erros; estratificar tamanho e precisão), GAP-23 (engine conservador; logs de tentativas insuficientes). Correferência e papéis entre orações, regência, voz real não calibrada, fontes não verificadas individualmente, regionalidade e história piloto, Word/macOS/modelos locais/Codex/Gemini não qualificados, avaliação humana e holdout independente pendentes, provider-env minimal por padrão pendente. Reconfirmar após #4.
- Ler README, ROADMAP, SKILL.md, docs/README.md, docs/releases/v0.10 e docs/releases/v0.10.5/{PLAN,GAP_REGISTER,FIRE_TRIAL_RESULTS,RELEASE_QUALIFICATION}. Classificar propostas como EXISTING/PARTIAL/REPRODUCED/UNKNOWN/DEFERRED antes de editar.

## 3. Arquitetura lógica

```mermaid
flowchart TD
  U[Pedido e material autorizado] --> A[Agente: intenção, escopo, risco]
  A --> D[Leitura nativa ou fallback qualificado]
  D --> C[TaskContext aberto]
  C --> K[Pesquisa seletiva]
  K --> L[Conhecimento, atlas, normas]
  C --> V[Perfil autoral consentido]
  C --> S[Ledger semântico e estrutural]
  L --> P[Diagnóstico e plano]
  V --> P
  S --> P
  P --> N{Mudança necessária?}
  N -->|Não| O[Original ou NO_CHANGE]
  N -->|Sim| W[Agente escreve candidata]
  W --> G[Guards por unidade e global]
  G -->|Problema| R[Correção dentro do orçamento]
  R --> W
  G -->|Sem sinal ou ambiguidade| J[Juízo contextual e revisão]
  J -->|Aceite conforme contrato| T[Entrega e limites]
  J -->|Não aceito| O
  O --> T
  T -. evidência autorizada .-> E[Observatory e evals]
  E -. proposta revisada .-> L
```

Ausência de alerta não prova equivalência. Juízo declarado em arquivo não comprova independência. Falha crítica não é liberada por estilo; falso alerta comprovado gera controle de regressão, não relaxamento cego. Detector externo é trilha isolada sem feedback para geração, seleção de candidata ou critérios de aceite.

## 4. Inteligência de Letras

Abranger ortografia, acentuação, hífen, pontuação, morfologia, flexão, concordância, regência/crase, colocação pronominal, sintaxe, semântica/polissemia, pragmática, coesão/coerência, progressão, correferência, argumentação, retórica, discurso, estilística, literatura, figuras, filologia, história da língua, sociolinguística, geolinguística, terminologia, gêneros e normalização. Diferenciar prescrição normativa, descrição do uso, preferência editorial, convenção técnica, exigência institucional e escolha autoral.

Evoluir status ERROR_CONFIRMED, ACCEPTABLE_VARIANT, STYLE_PREFERENCE, CONTEXT_DEPENDENT, LITERARY_CHOICE, UNCERTAIN com dimensões ortogonais para forma histórica, convenção técnica, escolha autoral, violação de norma, ambiguidade e conflito de fonte. Cada achado: span, justificativa, fonte, contexto, confiança, severidade, sugestão, efeito semântico, ação e reversibilidade. PROOFREAD mínimo; ambiguidade factual e citações literais não autocorrigidas.

Exemplos sintéticos:
- "A gente vai amanhã", "Me avisa quando chegar", "pra você": avaliar registro, não erro universal.
- "Fazem dois anos" em sentido temporal impessoal formal: diagnosticar; distinguir outros sentidos.
- "Pharmacia" em transcrição histórica: conservar; modernizar apenas quando pedido.
- "Nóis vai" em diálogo deliberado: respeitar intenção; formalizar quando explicitamente solicitado, preservando sentido.
- Anáfora, repetição poética, voz passiva científica, períodos longos, neologismos, conectivos: avaliar função, não penalizar universalmente.
- Pipeline de deploy e entidades técnicas: preservar. Não corrigir inglês como português.
- Texto já adequado (NO_CHANGE), erro humano natural, IA bem escrita de origem conhecida, texto misto e ambíguo: controles distintos.

## 5. Atlas linguístico, microvariação, história e comunidades

Evoluir packs e registry existentes para atlas lógico VLA (nome provisório), grafo de atestações e relações, não necessariamente banco de grafos. Isoglossas atravessam fronteiras; ausência na amostra não prova inexistência. Múltiplos sentidos e atestações; não atribuir exclusividade sem evidência. Regionalização só quando solicitada ou para preservar voz autorizada; respeitar restrições atuais até qualificação. Adaptação expressa exige fonte suficiente; evitar caricaturas.

Dimensões abertas: país/variedade (PT-BR prioritário), região, UF, município, bairro, rural/urbano, contato/migração, comunidade/geração explicitamente pedidas, século/década/intervalo, gênero, registro, canal, modalidade (fala/escrita/oralidade representada), público, tema, intenção, voz, intensidade, ortografia (diplomática/modernizada/contemporânea), fidelidade (reconstrução fundamentada/estilização/modernização). Separar época narrada, de escrita e revisão. Sotaque diz respeito à fonologia/prosódia; texto não reproduz som. Não alegar reconstrução exata de fala colonial sem gravações. IPA/transcrição apenas com evidência.

Contrato ilustrativo, não atestação:
```yaml
feature_id: example-001
language: pt
form: null
feature_type: lexical
attestations:
  - locality_id: null
    period: {from: null, to: null}
    modality: written
    genre: null
    register: null
    sense: null
    function: null
    population_scope: null
    count: null
    denominator: null
    sampling_method: null
    source_id: null
    locator: null
    license: null
    permitted_operations: []
    confidence: unknown
    evidence_status: UNVERIFIED
exclusive: false
counterexamples: []
generation_allowed: false
```

Casos de investigação, não atestações:
- Nordeste: Natal, Recife, Petrolina, Fortaleza, sertão/interior, Salvador, Maranhão. "boy" vocativo/pessoa versus inglês, office boy e Game Boy; não inserir em toda fala nordestina.
- SP: capital, periferias, Vale do Paraíba, Médio Tietê, interior e contato. "mano", "parça", "véi", "prosear": sentido, comunidade, geração, época e não exclusividade.
- Paraná/Curitiba/norte/divisas, SC, RS: "piá", "guri", "menino", "bah"; "pegamo", "peguemo", "compremo": estudar variedade, flexão, tempo/aspecto, não atribuir a todos os paranaenses. Formalizar preservando vocativo e tempo.
- Norte, Amazônia, Pará, Centro-Oeste, Pantanal, Goiás, Minas, ES, RJ e demais localidades: pesquisa por evidência, sem preencher lacunas artificialmente.
- Gamers, streamers, devs, esportes, hip-hop, skate, rural, ciência, literatura, internet: vocabulário especializado e mudança temporal; mistura, contato e alternância legítimos. Não impor pureza dialetal.
- Séculos XVI–XIX, Brasil Colonial, Império, Primeira República, jornais/cartas 1920–60, décadas 1960–90, internet 1990–2010, atualidade. Contato com línguas indígenas, africanas e outras; tradições documentais. Não confundir grafia arcaica com fidelidade histórica.
- Pedidos combinados: carta paulistana de 1950, diálogo atual de Natal/interior cearense, narrativa baiana de 1750, documento colonial, jornal de 1935, crônica carioca de 1920, Vale do Paraíba em 1985, poema oitocentista, jogo/romance com personagens distintos, modernização lado a lado.
- Anacronismo lexical, semântico, ortográfico, cultural e conceitual: data de atestação não implica origem; distinguir confirmado/provável/desconhecido.

Fluxo: interpretar dimensões livres e conflitos → pesquisar atlas, corpora e estudos datados → selecionar evidência pertinente à granularidade → planejar → gerar/editar → validar significado e adequação → declarar cobertura e limites. Se insuficiente, estilização rotulada ou abstenção. Watcher propose-only, revisão e testes antes da promoção, cache versionado, conflitos e validade. Offline usa evidência local.

## 6. Voz, ciência, documentos e templates

**Voice Profile v3:** calibração por autor/canal/gênero/época, comprimento e distribuição de sentenças, conectivos, pontuação, sintaxe, diversidade lexical, ritmo, parágrafos e drift por janelas. Separar tema/termos técnicos de estilo. Controlar gênero, coautoria, período, poucas amostras e mudança de registro. Não fabricar erros para imitar. Perfis derivados também privados. Priorizar estatística, few-shot autorizado e evals; LoRA/QLoRA apenas experimento futuro com volume, licença e benefício demonstrado; não treinar LLM do zero.

**Academic Intelligence:** resumo, introdução, métodos, resultados, discussão, conclusão, bibliografia e anexos; hipótese/proposta/associação/causalidade/resultado; citações/atribuições, números, unidades, intervalos, equações, símbolos, entidades científicas, tabelas, gráficos, referências cruzadas, texto bilíngue. Detectar inconsistência sem corrigir fato unilateralmente; nunca inventar fonte ou resultado.

**Template Intelligence:** identificar gênero, instituição, curso, periódico, evento, data e destino; pesquisar fonte primária (instruções aos autores, edital, template DOCX/LaTeX, norma); registrar URL pública, versão/vigência, escopo, direitos, acesso, regra verificável vs interpretação. Estados encontrado/provável/confirmado/não encontrado. Não presumir ABNT nem aplicar norma posterior retroativamente salvo atualização solicitada. Resolver conflito por regra aplicável ao destino e intenção do usuário. Consultar apenas dados públicos genéricos, nunca títulos/trechos privados.
- ABNT NBR 6022, 6023, 10520, 14724, 6028, 10719 (confirmar edição vigente e histórica), APA, Vancouver, IEEE, ENEM, guias institucionais/editoriais. Reusar Standards Registry/rubricas. Auditar margens, fontes, seções, títulos, paginação, referências, tabelas, legendas, limites; separar linguística, conformidade e ciência. Consulta não autoriza redistribuir norma.
- Native-first para PDF, DOCX, Markdown, LaTeX: leitura multimodal por host quando disponível, inventário de páginas/seções/partes, fallback local qualificado; PDF com colunas, quebras, cabeçalhos, numeração de linha, hifenização, OCR quando necessário, fórmulas, tabelas/imagens; DOCX com runs, estilos, comentários, campos, notas, seções, cronogramas, imagens e cabeçalhos/rodapés; proteger código/macros. Distinguir cobertura de texto, layout e multimodal.
- Original imutável, cópia revisada, diff por unidade, comentários, HTML/JSON, Word com alterações rastreadas quando qualificado; renderização real e structural diff. Checkpoint/resume, hash por unidade, idempotência, atomicidade, orçamento/retries/timeout, sem sobrescrita parcial.
- Authorship Evidence: recibo opcional de origem declarada, versão, modelos, finalidade, mudanças, aprovações, hash local e integridade; não prova identidade ou autoria humana; sem histórico fabricado.

## 7. Corpus humano e avaliação independente

Criar metodologia genérica Human Evidence Corpus (nome provisório VN-HEC), sempre local/privada por padrão e fora do checkout. Nenhum material particular entra no Git, histórico, LFS, fixtures, CI, logs, issues, PRs, screenshots, Observatory público ou serviços externos sem direitos específicos. Não publicar nomes, títulos, links, amostras, contagens individuais, metadados, hashes adivinháveis ou perfis identificáveis. Consentimento revogável e granular por operação (ler, extrair, calibrar, armazenar, enviar a provider/detector, publicar agregados, treinar), incluindo coautoria e licenças; negação por padrão. Separar escopo de acesso e autorização de uso. Testar redaction, exfiltração, revogação, exclusão, symlinks, caches e arquivos temporários. Relatórios públicos apenas agregados autorizados e não reidentificáveis. Usar fixtures sintéticas/públicas elegíveis nos testes públicos.

Estrutura privada proposta: raw/ (originais protegidos), normalized/ (texto e mapa de origem), metadata/ (permissões/proveniência), calibration/, development/, holdout/, annotations/, results/. Separar língua, cabeçalho, referências, citações, tabelas, fórmulas e coautoria; não contaminar perfil por conteúdo alheio. Deduplicação exata e aproximada por obra/versão; agrupar por documento e autor; splits congelados antes de desenvolvimento, sem parágrafos irmãos em treino/teste. Para perfil individual avaliar documentos inéditos do autor; para generalização reservar autores não vistos. Amostras já inspecionadas não são holdout independente. Pequeno n não ganha independência por segmentação. Datas anteriores a popularização de LLMs são evidência auxiliar, não prova de autoria. Solicitar novas amostras cegas e autorizadas.

Campanhas:
1. Preservação de textos humanos corretos e NO_CHANGE; erros naturais anotados; mutações controladas com oráculo; variantes benignas; conformidade acadêmica; idioma misto; documentos longos.
2. Braços: agente sem skill, prompt simples, concorrentes elegíveis, v0.10.0, v0.10.5, candidata, ablações de perfil/contexto/conhecimento/gates em sandbox experimental (nunca entrega desprotegida). Mesmos inputs, modelo/host/versão, orçamento e repetições; controles e logs de invalidez. Skill real, engine e direto separados; ativação espontânea, explícita, non-trigger, coexistência, versão carregada, execução efetiva. Claude Code/Codex/Gemini/modelos locais quando disponíveis; distinguir stub e execução real.
3. Métricas separadas: fidelidade semântica, naturalidade, gramática, voz, intenção, adequação de gênero/registro, estrutura, custo, latência, cobertura, falsos positivos e negativos, abstenção, falhas e satisfação. Intervalos e denominadores por documento/autor, pares e estratos; não agregar escalas incompatíveis. Meta-avaliação do juiz e mutação do grader; controles bons/ruins/ambíguos, holdout independente, comparação com ruído do controle, não ajustar limiar após ver holdout.
4. Avaliação cega por autores consentidos (voz/intenção), especialistas em Letras (diagnóstico), especialistas de domínio (fidelidade técnica) e falantes das variedades (adequação regional); juízes de outro fornecedor/modelo com independência observável. Escala 1–5 com âncoras, preferência pareada e justificativa; concordância, divergência, adjudicação, limitações, separar autoria declarada e julgamento. Não confundir avaliação independente com autoavaliação.
5. Regional Accuracy, Historical Accuracy, Anachronism, Microregional, Cross-Regional, Dialect Morphology, Temporal Lexicon, Community Language, Dialect Contact, Register Switching, Polysemy, Unseen Locality, Regional False Positives, Stereotype Guard, Historical Orthography/Semantics, Genre Fidelity, Native Speaker Review. Cruzar região/época/gênero; testar mistura legítima, controles sem atestação, capacidade de abstenção e pesquisa de contextos inéditos.
6. Semantic Ledger: números, datas, negação, modalidade, exceção, compromisso, atribuição, agente/paciente, causalidade, escopo, relações discursivas, correferência entre seções, omissões, controles de paráfrases/Unicode/layout. Regressão de falso verde e falso vermelho, mutação e replay.
7. Documentos: unidade e documento completo, identidade estrutural, relações de células/legendas/citações, comparação visual, falha injetada, recuperação e orçamento.

### Detectores de IA: auditoria isolada

Reusar scripts/detector_bench.py e evals/external_detection/{adapters.py,protocol.py,manifest.json}. Registro histórico LIVE_NOT_RUN com zero amostras; não declarar resultado. H0 humano de origem declarada/evidência consentida, H1 revisão editorial do humano, A0 IA de modelo/versão/parâmetros conhecidos, A1 revisão editorial de IA; origens não mudam. Medir falsos positivos sobre H0/H1, sensibilidade sobre A0/A1, discordância e variação de classificação pareada como descrição experimental, não meta de redução. Fixar versão/idioma/limites/threshold do fornecedor e data; não tratar score como probabilidade calibrada de autoria. Não realimentar score no engine, iterar para reduzir score, selecionar candidata por detector ou certificar texto como humano. Separar revisão legítima da auditoria. Upload exige autorização por item e por execução, licença, termos/retenção e dados elegíveis; não usar materiais privados por padrão. Adapters mock e live separados; ausências NOT_RUN/BLOCKED. MULTITuDE/RAID como referências de metodologia, não oráculos.

## 8. Pesquisa e concorrentes (candidatos, não adoção)

Inventário inicial para auditoria posterior; conferir URL, versão, manutenção, licença, direito por operação, código/docs, limites, suporte PT-BR, execução real, custo e vantagem incremental. Registrar ADOPT/ADAPT/EXPERIMENT/REJECT. Não incorporar livros/normas/corpora protegidos integralmente no MIT. Pesquisas anteriores sobre spaCy, LanguageTool e NLI não justificaram adoção; retestar apenas hipótese material com novos controles.

| Área | Referências públicas candidatas | O que estudar |
|---|---|---|
| Agent skills | [blader/humanizer](https://github.com/blader/humanizer), [work-humanizer](https://github.com/phuryn/work-humanizer), [vinicq/humanizer](https://github.com/vinicq/humanizer), [paper writing](https://github.com/CurryTang/humanizer-for-paper-writing), [raum01/humanizer](https://github.com/raum01/humanizer), [Agent Skills](https://agentskills.io/specification) | ergonomia, ativação, revisão, preservação, comparação por braços |
| Correção | [LanguageTool](https://github.com/languagetool-org/languagetool), [CoGrOO](https://cogroo.sourceforge.net/), [VERO](https://pt-br.libreoffice.org/projetos/vero/), [Hunspell](https://github.com/hunspell/hunspell), [Vale](https://github.com/vale-cli/vale) | regras, explicação, dicionários, lint de guias |
| NLP e estilo | [spaCy](https://spacy.io/), [Stanza](https://stanfordnlp.github.io/stanza/), [UDPipe](https://ufal.mff.cuni.cz/udpipe), [UD](https://universaldependencies.org/), [Stylo](https://github.com/computationalstylistics/stylo), [ASSIN2](https://sites.google.com/view/assin2/) | sintaxe, entidades, estilometria, inferência (não oráculo universal) |
| Revisores | [DeepL Write](https://www.deepl.com/write), Grammarly, QuillBot, Paperpal, Writefull, Trinka | UX, modos de intervenção, escrita científica; não presumir PT-BR ou APIs |
| Documentos | [GROBID](https://github.com/kermitt2/grobid), [Docling](https://github.com/docling-project/docling), [Pandoc](https://pandoc.org/), [CSL](https://citationstyles.org/), [abnTeX2](https://www.abntex.net.br/), [Crossref](https://www.crossref.org/), Zotero | parsing, referências, templates, fidelidade |
| Gramática e uso | [VOLP/ABL](https://www.academia.org.br/nossa-lingua/busca-no-vocabulario), [Ciberdúvidas](https://ciberduvidas.iscte-iul.pt/), [Abralin](https://www.abralin.org/), [NILC](https://www.nilc.icmc.usp.br/) | fontes normativas e descritivas, conflitos e contexto |
| Oralidade e região | [ALiB](https://alib.ufba.br/), ALiPE, ALMASPE, ALPR, ALERS, VARSUL, ALIP, [SP2010](https://projetosp2010.fflch.usp.br/), [C-ORAL-BRASIL](https://www.c-oral-brasil.org/), NURC, Português Popular de SP | microvariações, amostra, fonologia, morfossintaxe, comunidades |
| História | [PHPB](https://www.phpb.net/), [LHisPB](https://www.uel.br/lhispb/), [DHPB](https://dicionarios.fclar.unesp.br/dhpb/), [Tycho Brahe](https://www.tycho.iel.unicamp.br/corpus/), CE-DOHS, [PHPP](https://phpp.fflch.usp.br/corpus), [HistLing](https://histling.letras.ufrj.br/index.php/corpus.html), [Hemeroteca](https://bndigital.bn.gov.br/hemeroteca-digital/), Bluteau | cartas, manuscritos, imprensa, atestações e anacronismos |
| Corpora modernos | [Carolina](https://corpuscarolina.ime.usp.br/pt-br/), CoMET, UD Portuguese, outros corpora registrados | diversificação, licenças por texto/operação, splits |
| Normas | [FAPESP](https://fapesp.br/), bibliotecas e regulamentos universitários, periódicos, ABNT/APA/IEEE/ICMJE | descoberta por época/destino, confirmação do template |
| Auditoria de detectores | GPTZero, Copyleaks, Originality.ai, Pangram, Turnitin, [MULTITuDE](https://aclanthology.org/2023.emnlp-main.616/), [RAID](https://aclanthology.org/2024.acl-long.674/) | falsos positivos, idioma, sensibilidade, termos e metodologia, sem evasão |

Bibliografia linguística candidata: Moderna Gramática Portuguesa; Nova Gramática do Português Contemporâneo; Gramática de Usos do Português; Nova Gramática do Português Brasileiro; Gramática do Português Brasileiro; Preconceito Linguístico; pesquisas de linguística textual, gêneros, discurso, argumentação e filologia. Verificar edições, escopo, fontes precisas e direitos; não redistribuir obras.

## 9. Experiência de uso

Manter PRESERVE, REVIEW, PROOFREAD, POLISH, ADAPT, CREATE conforme contrato. Avaliar perfis compostos (ACADEMIC_REVIEW, TEMPLATE_AUDIT, TEMPLATE_ADAPT, HISTORICAL_REVIEW, LITERARY_REVIEW, TEACH, DEEP_REVIEW), sem duplicar CLI. Pedidos livres: "corrija só português", "explique esta crase", "encontre o template", "preserve minha voz", "carta paulista de 1950", "revise PDF mantendo equações", "README a partir do repo sem inventar fatos". Context Studio opcional com dimensões abertas e status real. Instalação simples, doctor/demo, dry-run, exemplos PT-BR, erros acionáveis, operação offline, hosts/provedores qualificados por evidência. Fluxo proporcional, gates essenciais nunca omitidos; preservar retorno do original. Knowledge Watcher report/propose, nunca apply automático.

## 10. Roadmap sugerido

| Versão | Foco |
|---|---|
| 0.10.5 | Reconciliar #4 e R1–R18, qualificação conforme política |
| 0.11.0 | Human Evidence + Independent Linguistic Quality: correção contextual, perfil piloto, naturalidade, ativação, independência, contratos regionais/históricos e descoberta piloto de templates |
| 0.12.0 | Native Document & Template Intelligence: multimodal, normas, estrutura, edição segura, ciência |
| 0.13.0 | Regional, Historical, Cultural & Author Intelligence: microvariação, atlas, história, comunidades, voz longitudinal, revisores |
| 0.14.0 | Universal Integration & DX: hosts, modelos locais, instalação e integrações |
| 1.0.0 | Contratos estáveis, qualidade independente, compatibilidade, cobertura e segurança declaradas |

Números propostos, não compromissos. CPs são unidades rastreáveis, não pontos obrigatórios de parada. Continuar quando autorizado, parar por risco, bloqueio material ou efeito externo não autorizado.

| CP | Saída | VN-E (#5) |
|---|---|---|
| 0 | Reconciliar #4/#5, AS_IS, critérios/orçamento congelados | E01 |
| 1 | Pesquisa e concorrentes, decisões documentadas | E03/E07/E09 |
| 2 | Governança e ingestão local autorizada, splits | E09 |
| 3 | Extração normalizada rastreável e cobertura | E05 |
| 4 | Voice Profile/Drift piloto com controles | E02/E07 |
| 5 | Correção contextual, ciência, contratos de atlas/normas | E04/E05 |
| 6 | Naturalidade, intenção, correferência, falsos alertas, retries | E02/E03/E07 |
| 7 | Auditoria independente de detectores | E02/E09 |
| 8 | Provas de fogo reais e inéditas | E03/E07 |
| 9 | Revisão cega, outro fornecedor, holdout independente | E02 |
| 10 | Ativação, versão, identidade, non-trigger, hosts | E06 |
| 11 | Dogfood recíproco real, correções no dono | E10 |
| 12 | Observatory: eixos separados, cobertura, revisão, limites | E02/E03 |
| 13 | Regressão, mutation, segurança, custo, retomada, performance | E03/E08 |
| 14 | Docs canônicos, migração, CLI, instalação, privacidade | E06/E08/E09 |
| 15 | Qualificação, CI manual, integração/tag/release se autorizado | E01 |

## 11. Critérios de saída (congelar valores quantitativos no CP0)

- Q01 rastreabilidade requisito→caso→resultado→gap→correção→regressão; holdout antigo intacto.
- Q02 zero regressão crítica conhecida; preservar fatos, condições, citações e entidades; explicitar riscos residuais.
- Q03 ganho editorial demonstrado nas tarefas que requerem edição, contra controle e ruído, sem sacrificar fidelidade.
- Q04 falsos alarmes e NO_CHANGE em textos corretos medidos; revisão linguística especialista.
- Q05 consentimento/splits verificados, privacidade, redaction, revogação e exfiltração testados.
- Q06 ativação e fluxo efetivo separados, versão observada, non-trigger, coexistência; fallback não equivale a qualificação.
- Q07 contextos inéditos, microvariação, história e normas com fonte independente; abstenção correta.
- Q08 documentos complexos, preservação estrutural, recuperação e custo.
- Q09 detector só auditoria independente, sem seleção por pontuação.
- Q10 revisão cega e independência observável; indisponível = INCOMPLETE/NOT_RUN, não PASS.
- Q11 dogfood real com versões e ferramentas observadas, correções no dono; não apenas estático.
- Q12 regressão local e pacote instalado, mutation, docs/links/UX, performance comparável, segurança; CI manual apenas no final autorizado.
- Q13 release somente se critérios aplicáveis satisfeitos; SHA, tag anotada, release notes, hashes, migração e limitações.

Integração opcional: PBD (requisitos), FTD (casos), FTE (execução), Assertiva (auditoria/execução), QE Engineering Skill (qualidade), Derivanta Framework (evals), Derivanta Engine (verificações), VozNativa (autoauditoria). Preservar IDs, resultados, números, métricas, estados e comandos. Dogfoods reais em trilhas separadas, red-to-green, replay e PR upstream; não divulgar inputs privados. Reusar critérios do #5, sem circular self-certification. CI workflow_dispatch apenas na qualificação final autorizada, mantendo orçamento. Nenhum merge/tag/release/dispatch nesta proposta.

Decisões abertas: consentimento, direitos, ferramentas e revisores disponíveis, template aplicável, metas numéricas, grafo físico, custo de dependências opcionais, evidência suficiente e renderização. Tudo NOT_RUN até evidência real.

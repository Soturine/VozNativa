# VozNativa

**Reescrita de texto em português brasileiro que preserva o que o texto diz e verifica isso antes de entregar.**

VozNativa ajusta um texto à voz do autor, ao canal e ao público e confere com gates determinísticos os invariantes que sabe verificar: números, datas, negações, condições, modalidade, nomes, e sinais de ação ou compromisso perdidos. Os gates não provam que o sentido foi mantido. Quando acham um problema, a candidata é reprovada ou vai para revisão; quando não acham nenhum, o resultado continua `unverified` até um juiz ou uma pessoa confirmar. Se nada passa, o engine devolve o original. Funciona como **Agent Skill** (Claude Code, Codex, Gemini CLI e outros hosts que leem `SKILL.md`) e como **pacote Python com CLI**.

> Pergunta que guia o projeto: *como esta pessoa escreveria este conteúdo, neste canal, para este público, sem perder fatos, intenção ou registro?*

| Para quem | Para quê |
|---|---|
| quem escreve em PT-BR com ajuda de modelos | tirar fórmulas ("É importante destacar que…") sem mudar o sentido |
| quem integra LLMs em produtos e agentes | um gate que reprova reescritas que alteram valores, negação, modalidade ou condições |
| quem revisa documentos longos | reescrita por seções com validação do documento inteiro |
| quem pesquisa PT-BR | registro de corpora com licença por operação, benchmarks congelados, avaliação fora de distribuição |

**Estado:** `0.22.0rc1`, **release candidate** (não estável); não publicada no PyPI; a última estável continua `0.10.0`. Candidata porque a 1.0 depende de duas coisas que o código não resolve: revisão humana cega e holdout independente (o pacote de revisão está pronto; falta quem revise). A exposição histórica de privacidade (Q05) teve o risco aceito pelo mantenedor. Sobre a `0.21.0rc1`: a correção automática deixa de tirar a crase certa antes de adjetivo ("à regular participação"); o pronome depois de "e" ("e os coloca") não é mais tomado por erro de concordância; uma hora escrita "14h30min" passa a ser protegida; e o atlas ganha 109 registros regionais de 1889, que só aparecem quando a pessoa pede um período igualmente antigo. As duas regras do diagnóstico só puderam ser conferidas no desenvolvimento, porque o nono conjunto, escolhido por regra antes de qualquer leitura, não tem os casos; nele, nada piorou. Matriz de promessas em [`docs/releases/v0.14/PROMISE_MATRIX.md`](docs/releases/v0.14/PROMISE_MATRIX.md), com os deltas da [v0.15](docs/releases/v0.15/PROMISE_MATRIX.md), da [v0.16](docs/releases/v0.16/PROMISE_MATRIX.md), da [v0.17](docs/releases/v0.17/PROMISE_MATRIX.md), da [v0.18](docs/releases/v0.18/PROMISE_MATRIX.md), da [v0.19](docs/releases/v0.19/PROMISE_MATRIX.md), da [v0.20](docs/releases/v0.20/PROMISE_MATRIX.md), da [v0.21](docs/releases/v0.21/PROMISE_MATRIX.md) e da [v0.22](docs/releases/v0.22/PROMISE_MATRIX.md); achados e limites em [`docs/releases/v0.22/AUDIT.md`](docs/releases/v0.22/AUDIT.md); histórico em [`CHANGELOG.md`](CHANGELOG.md). Testes aprovados não comprovam equivalência semântica: nenhum verificador determinístico prova que uma reescrita preserva o sentido, e a ferramenta pede julgamento ou revisão humana sempre que não há identidade.

A Skill entrega o texto acompanhado de um relatório HTML local. Ele mostra o antes e o depois, liga cada justificativa ao trecho correspondente e expõe o resultado das checagens. [Exemplo de relatório](docs/observatory/relatorio-exemplo.html) · [Como gerar pela CLI](docs/guide/AGENT_SKILL.md#relatório-local-de-revisão).

## Em 30 segundos

Um texto com duas fórmulas vazias e uma restrição de orçamento ([`examples/quickstart/original.txt`](examples/quickstart/original.txt)):

> É importante destacar que o relatório trimestral será enviado até sexta-feira, 14/11/2025. Vale ressaltar que o orçamento não pode ultrapassar R$ 12.000,00.

Três candidatas de reescrita, checadas pelo gate (saídas reais desta versão):

| Candidata | `voznativa compare` | Por quê |
|---|---|---|
| "O relatório trimestral será **encaminhado** até sexta-feira, 14/11/2025. O orçamento **não** pode passar de R$ 12.000,00." | `no_deterministic_issues` (exit 3) | valores, negação e ação mantidos. Isso **não** certifica a equivalência: o relatório diz `semantic_equivalence: unverified` e registra a troca de verbo (`predicate_replaced`, informativo) para um juiz ou uma pessoa confirmar |
| "O relatório trimestral será encaminhado até sexta-feira, 14/11/2025. O orçamento pode passar de R$ 12.000,00." | `fail` (exit 1), `negation_changed` crítico | a negação sumiu |
| "O relatório trimestral **vai até** sexta-feira, 14/11/2025. O orçamento não pode passar de R$ 12.000,00." | `review_required` (exit 2), `predicate_missing` | valores e negação ficaram, mas a ação de enviar sumiu: sobrou só um verbo leve. É um sinal de risco para revisão, não uma prova de erro |

Dentro do `rewrite`, uma candidata que falha nunca é entregue: depois das tentativas, o engine devolve o **original** com `returned_original`.

## Funcionalidades

| Grupo | O que faz | Estado |
|---|---|---|
| **Semantic Ledger e `compare`** | inventário de valores (números por extenso, datas, horas, dinheiro, versões, caminhos), negação, modalidade, quantificadores, condições, causalidade, atribuição, papéis agente/paciente; mudanças dentro de uma frase e entre frases e parágrafos (negação deslocada, frase que retoma a anterior movida, frase curta acrescentada); relações discursivas por família (concessão virando causa, contraste virando consequência, causa inventada entre fatos justapostos) e ação coordenada perdida (v0.10); juiz de modelo só aprova com independência observável | IMPLEMENTED; pronomes e correferência: NOT_IMPLEMENTED |
| **Context Router (contrato v3)** | 14 dimensões (gênero, canal, registro, época do texto, variedade, estrutura, público…) com valor, fonte e confiança; abstém-se (`unknown`) em vez de chutar e mantém proteções conservadoras | IMPLEMENTED |
| **Contexto aberto (TaskContext)** | qualquer atributo da tarefa (`--attr tone=cordial`, `--attr "genre=roteiro de podcast"`, listas para texto misto) com proveniência e confiança; gênero novo sem código; desconhecido, misto e conflitos relatados com a escolha conservadora feita; campos de segurança recusados; proposta de um agente (`context --interpret-prompt`) nunca vence o pedido do usuário; norma (Enem) só oferecida, aplicada com perfil do documento ([v0.10](docs/releases/v0.10/CONTEXT_AND_KNOWLEDGE.md)) | IMPLEMENTED; com modelo real sem ganho demonstrado (n = 1, [avaliação](docs/releases/v0.10/EVALUATION.md)) |
| **Conhecimento linguístico** | registro com fontes (natureza prescritiva/descritiva, licença, acesso); o escritor recebe só o que o texto pede, com motivo e orçamento; variante legítima marcada como tal; entrada com cara de instrução é recusada; `knowledge list \| select` | IMPLEMENTED; enunciados escritos para o projeto, fontes citadas sem verificação página a página |
| **Knowledge Watcher** | `knowledge check \| status \| proposals`: fontes oficiais (PyPI, treebanks UD, Crossref, Inep) consultadas com GET condicional e bloqueio de endereço privado; mudanças viram propostas para uma pessoa, nunca aplicadas ([v0.10](docs/releases/v0.10/KNOWLEDGE_WATCHER.md)) | IMPLEMENTED (report/propose); agendamento: SCHEDULER_READY, não ativo |
| **Planner e Rewrite Engine** | decide por frase o que manter, cortar ou reescrever; não chama o modelo quando não há o que mudar (`NO_CHANGE`); valida, tenta de novo, devolve o original se nada for seguro | IMPLEMENTED |
| **Documentos longos** | `rewrite --long-form`: unidades sem perda, código/tabelas/citações/verso nunca enviados ao modelo, nomes e siglas carregados entre unidades, validação global e reversão de unidades que quebram o documento; memória editorial entre unidades (grafia dos termos, aberturas já repetidas) e sinal `style_convergence` quando a reescrita faz as unidades convergirem para a mesma abertura ([v0.9](docs/releases/v0.9/EDITORIAL.md)) | IMPLEMENTED; executado com provider real (`claude -p`) em dois dogfoods com documentos acadêmicos de 7.300 e 8.300 palavras, que acharam e corrigiram DF-01 a DF-09 ([TG1](docs/releases/v0.8/DOGFOOD_TG1.md), [TCC2](docs/releases/v0.8/DOGFOOD_TCC2.md)); escritor e juiz eram o mesmo modelo |
| **Pattern Library e camada PT-BR** | 27 padrões editoriais por gênero e posição; PT-PT × PT-BR (falsos amigos não trocados às cegas; grafia anterior à reforma ortográfica não é PT-PT) | IMPLEMENTED; limiares calibrados só em parte |
| **Análise verbal** | tempo, modo, pessoa e perífrases por regras, com abstenção; sinaliza mudança de tempo verbal na reescrita | IMPLEMENTED (93–97% de acerto nas análises únicas, medido contra Universal Dependencies) |
| **Diagnóstico do original** | `diagnose`: erro formal (concordância nominal, "fazer"/"haver" impessoais, crase, "daqui há", "seje", "menas"…), contradição interna, escolha legítima, licença literária, ambiguidade; cada achado com status (`ERROR_CONFIRMED`, `ACCEPTABLE_VARIANT`, `STYLE_PREFERENCE`, `CONTEXT_DEPENDENT`, `LITERARY_CHOICE`, `UNCERTAIN`): "tem muita gente" numa mensagem é variante, não erro; texto em inglês não é corrigido como português; modos `PRESERVE`, `REVIEW`, `PROOFREAD`, `POLISH`, `ADAPT` | IMPLEMENTED; regência não coberta |
| **Voice Profile e Voice Contract** | hábitos do autor por canal, sem guardar texto | IMPLEMENTED; limiares sem calibração com amostras reais |
| **Gíria, comunidade, região** | mantém a gíria do autor e o sentido pelo contexto ("de boa qualidade" não é gíria); nunca acrescenta gíria, termo de comunidade ou regionalismo sem evidência | IMPLEMENTED; packs regionais e de comunidade em estado piloto/E0 |
| **Corpus Registry** | 45 fontes; 7 integradas à avaliação (notícia, blog, acadêmico, tweets, avaliações, literatura do séc. XIX, traduções); política de dados por operação | IMPLEMENTED |
| **DOCX e PDF** | DOCX: extração com cobertura (partes e elementos lidos e não lidos: cabeçalho, rodapé, notas, comentários, texto apagado de revisões, imagens, equações), riscos do pacote (macro, assinatura, relação externa), reescrita numa cópia relida e conferida antes de existir (subconjunto: parágrafos de texto com formatação uniforme; tabelas, campos, notas, comentários e revisões existentes intactos). PDF: extração rastreável por página com páginas sem texto e com imagem, notas numa cópia ([v0.9](docs/releases/v0.9/DOCUMENTS.md), [v0.12](docs/releases/v0.12/PLAN.md)) | IMPLEMENTED (subconjunto declarado); abertura e render no Word 16 observados num documento escrito pelo próprio Word; **não** é controle de alterações; documento assinado não é editado; PDF sem OCR, sem caixas por palavra, sem edição do layout |
| **Integridade e proveniência** | `integrity`: caracteres invisíveis, bidi, tags, homóglifos; cada `rewrite` devolve um registro de proveniência sem o texto | IMPLEMENTED; não detecta nem remove marca d'água estatística |
| **Benchmarks e assurance** | suítes congeladas, `ptbr-bench-v5` fora de distribuição, qualificação local, evidência de CI vinculada ao SHA | IMPLEMENTED; braços com modelo e revisão humana: NOT_RUN |
| **Benchmark de detectores de IA** | adapters e protocolo H0/H1/A0/A1 para *medir* detectores, nunca para contorná-los | infraestrutura IMPLEMENTED; execução real: NOT_RUN |

## Como funciona

```mermaid
flowchart TD
  IN[Texto + pedido] --> R[Context Router<br/>contrato v3]
  R --> L[Semantic Ledger<br/>valores e marcadores]
  R --> P[Patterns + camada PT-BR<br/>+ diagnóstico]
  VP[Voice Profile] --> VC[Voice Contract]
  R --> VC
  L --> PL[Planner]
  P --> PL
  PL -->|nada a mudar| NC[NO_CHANGE<br/>sem chamar modelo]
  PL -->|editar ou transformar| E[Rewrite Engine]
  VC --> E
  D[Plano de documento<br/>unidades e proteções] --> E
  E <-->|prompt / candidata| PR[Provider<br/>comando, agente, Emulate]
  E --> G[Gates: compare + guards<br/>por unidade e no documento]
  G -->|fail| RET[tenta de novo<br/>ou devolve o original]
  G -->|limpo| J[Juiz LLM ou revisão humana assinada]
  J --> OUT[Resultado + relatório + proveniência]
  CR[(Corpus Registry)] -.calibra e avalia.-> P
```

Em texto: o **Router** monta o contrato de contexto; o **Ledger** extrai o que não pode mudar; padrões e diagnóstico dizem o que soa como fórmula ou erro; o **Planner** decide se há algo a fazer; o **Engine** chama o provider só quando precisa, valida cada candidata com o `compare` e os guards (por unidade e, em documentos longos, no documento inteiro) e devolve o original quando nada passa. Passar nos gates **não** prova equivalência: o melhor resultado sem juiz é `needs_judgment`.

## Instalação

Requer Python 3.11+. A v0.10.0 foi qualificada localmente no Windows (3.11 e 3.12) e pela CI manual em Linux e Windows com 3.11, 3.12 e 3.13 (resultado em [`RELEASE_QUALIFICATION.md`](docs/releases/v0.10/RELEASE_QUALIFICATION.md)). A única dependência obrigatória é PyYAML. O pacote não está no PyPI; instale a partir do repositório.

**Windows (PowerShell)**

```powershell
git clone https://github.com/Soturine/VozNativa.git
cd VozNativa
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .
voznativa --version
```

**Linux / macOS**

```bash
git clone https://github.com/Soturine/VozNativa.git
cd VozNativa
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
voznativa --version
```

Para desenvolver, use `python -m pip install -e .`. O wheel inclui `references/` e os dados, então os comandos funcionam fora do checkout.

## Primeiro uso (sem modelo, sem chave)

Dois comandos funcionam de qualquer pasta, sem arquivo nenhum:

```bash
voznativa doctor    # confere Python, dependências e dados do pacote; não usa rede nem lê textos
voznativa demo      # o quickstart abaixo, com textos embutidos; não chama modelo nem grava arquivo
```

Os comandos abaixo rodam localmente, a partir da raiz do repositório.

```bash
voznativa compare examples/quickstart/original.txt examples/quickstart/candidata-boa.txt    # exit 3: nada achado, falta juiz
voznativa compare examples/quickstart/original.txt examples/quickstart/candidata-ruim.txt   # exit 1: negação removida
voznativa compare examples/quickstart/original.txt examples/quickstart/candidata-perde-acao.txt  # exit 2: ação sumiu
voznativa plan examples/quickstart/original.txt      # decisão "edit": cortar as duas fórmulas
voznativa plan examples/quickstart/email.txt         # decisão "no_change": o e-mail já está bom
voznativa diagnose examples/quickstart/erros.txt     # "o o" repetido; terça-feira não é 13/11/2026
voznativa rewrite examples/quickstart/erros.txt --mode PROOFREAD --text-only
voznativa route examples/quickstart/email.txt        # contrato de contexto (gênero, estrutura, proteções)
```

O `PROOFREAD` só aplica correções formais de alta confiança e passa o resultado pelo `compare`; a data inconsistente fica como sugestão, porque mudar um fato exige autorização. Um erro formal confirmado sem correção determinística ("nós vai" num e-mail) vai ao modelo quando há um configurado (`--cmd`, `--api-url`); sem modelo, o resultado lista o erro em `pending_formal_errors`.

## Com um provider

O `rewrite` chama um comando que lê o prompt no stdin e escreve a resposta no stdout. Para ver o ciclo inteiro sem credencial, o repositório traz um **stub determinístico** (não é um modelo: só remove duas fórmulas). O provider roda num diretório temporário vazio, então passe o caminho absoluto.

```powershell
voznativa rewrite examples\quickstart\original.txt --cmd "python $PWD\examples\quickstart\stub_provider.py"
voznativa rewrite examples\quickstart\documento-longo.md --long-form on --segment-words 80 --cmd "python $PWD\examples\quickstart\stub_provider.py"
```

```bash
voznativa rewrite examples/quickstart/original.txt --cmd "python $PWD/examples/quickstart/stub_provider.py"
voznativa rewrite examples/quickstart/documento-longo.md --long-form on --segment-words 80 --cmd "python $PWD/examples/quickstart/stub_provider.py"
```

Resultado real do documento longo: 8 unidades, 6 reescritas, bloco de código e tabela protegidos (nunca enviados), validação global sem problemas, desfecho `needs_judgment`, 6 chamadas ao provider. Caminho com espaços: use a forma JSON, `--cmd '["python", "C:/caminho com espaço/stub_provider.py"]'`.

Com um agente de verdade (consome a sua conta e envia o texto ao provedor do modelo):

```bash
voznativa rewrite texto.txt --cmd '["claude", "-p", "--tools", ""]' --judge-cmd '["claude", "-p", "--tools", ""]' \
  --provider-env minimal --provider-env-allow ANTHROPIC_API_KEY
```

Desligue as ferramentas do agente (`--tools ""`): o diretório temporário **não é sandbox**. Desfechos: `accepted`, `needs_judgment`, `needs_review`, `no_change`, `returned_original`, `provider_error`.

Com um servidor local no formato chat-completions (Ollama, llama.cpp `llama-server`, LM Studio), sem chave e sem o texto sair da máquina:

```bash
voznativa rewrite texto.txt --api-url http://localhost:11434/v1 --api-model <modelo>
```

Endereço que não seja local é recusado sem `--api-allow-remote`; a chave, quando houver, vem da variável indicada em `--api-key-env`. Estado: adapter testado contra servidor HTTP local com respostas fixas; execução com modelo local real ainda não registrada ([INTEGRATIONS.md](docs/releases/v0.9/INTEGRATIONS.md)). Escritor e juiz do mesmo modelo, ou do mesmo CLI de agente sem prova de modelo diferente, contam como autoavaliação e não aprovam nada; desde a v0.10, juiz de relação desconhecida também não aprova, e modelo diferente do mesmo fornecedor aprova com independência parcial registrada ([migração](docs/releases/v0.10/MIGRATION.md)).

Para não repetir as opções, ponha-as no arquivo do usuário (`voznativa config` mostra o caminho e de onde vem cada valor). Precedência: flag > `.voznativa.toml` do projeto > arquivo do usuário > padrão. O arquivo do projeto **não pode** definir `cmd`, `judge_cmd` nem o ambiente do provider: um repositório clonado não escolhe o que roda na sua máquina.

```toml
# arquivo do usuário, por exemplo %APPDATA%\voznativa\config.toml ou ~/.config/voznativa/config.toml
[rewrite]
cmd = '["claude", "-p", "--tools", ""]'
provider_env = "minimal"
max_calls = 60
```

`voznativa rewrite texto.txt --dry-run` mostra o plano, as unidades e o teto de chamadas sem iniciar o provider; `voznativa doctor` confere se o comando configurado existe e está isolado, sem chamá-lo (`--probe-provider` faz uma chamada real, que pode custar).

## Como Agent Skill

| Host | Instalação |
|---|---|
| Claude Code | plugin pela marketplace deste repositório (`.claude-plugin/`) ou copie a pasta para `~/.claude/skills/voznativa` |
| Codex | `.agents/skills/voznativa` no repositório ou `~/.agents/skills/voznativa` |
| Gemini CLI | `gemini skills install <url-do-repositório> --consent` ou copie para `.gemini/skills/voznativa` |
| Outros | qualquer host que leia `SKILL.md` |

A pasta instalada deve se chamar `voznativa`. O procedimento que o agente segue (rota → plano → prompt → candidata → gate → juiz) está em [`SKILL.md`](SKILL.md).

## CLI

`voznativa --help` lista os 40 subcomandos. Os mais usados:

| Comando | Para quê |
|---|---|
| `doctor` / `demo` | conferir a instalação (cada problema com categoria e ação); ver compare, plan e diagnose funcionando sem modelo |
| `config` | configuração efetiva do `rewrite` e a origem de cada valor |
| `docx extract \| apply \| check`, `rewrite X.docx --docx-out Y.docx` | Word: parágrafos editáveis × protegidos, cobertura e riscos do pacote, reescrita numa cópia relida e conferida antes de ser entregue; o original nunca é gravado |
| `pdf extract \| annotate` | PDF (dependência opcional pypdf, `pip install "voznativa[pdf]"`): texto por página com equações e código protegidos; notas numa cópia |
| `compare ORIGINAL CANDIDATA` | gate semântico; exit 0 ok, 1 fail, 2 revisão, 3 precisa de juiz |
| `plan TEXTO` | o que mudar, por quê e quanto, sem modelo |
| `rewrite TEXTO --cmd …` | ciclo completo; `--long-form`, `--mode`, `--protect`, `--judge-cmd`, `--dry-run` |
| `diagnose TEXTO` | erros, contradições e escolhas legítimas do original |
| `route TEXTO` | contrato de contexto |
| `context TEXTO --attr NOME=VALOR` | contexto aberto da tarefa (atributos, hipóteses, desconhecido/misto); `--interpret-prompt` para um agente propor |
| `knowledge list \| select \| sources \| check \| status \| proposals` | conhecimento linguístico com fontes; Knowledge Watcher (report/propose) |
| `profile AMOSTRAS…` / `contract TEXTO` | perfil de voz e contrato de voz |
| `integrity TEXTO` | auditoria de caracteres; exit 2 quando há algo suspeito |
| `corpus list \| permissions \| prepare \| evaluate` | Corpus Registry e política de dados |
| `review` / `blind-*` | revisão humana assinada e revisão cega pareada |
| `genres resolve "GÊNERO" \| list` | catálogo aberto de gêneros: o que preservar, o que é legítimo e o que uma edição quebra, para qualquer gênero nomeado em texto livre (híbrido traz mais de uma convenção; gênero novo, caminho genérico); referência, nunca regra (v0.14) |
| `atlas query \| suggest \| coverage \| places \| orthography` | atlas linguístico: variação atestada por lugar, época e modalidade, com fonte e amostra; abstém-se onde a evidência não chega; marcas ortográficas datadas como sinais (v0.14) |
| `standards list \| resolve` / `rubric TEXTO --document-profile P` | qual edição de norma, edital ou cartilha vale para o documento na data dele; critérios objetivos checados só onde verificados, nunca nota ([normas](docs/releases/v0.8/DOCUMENT_STANDARDS.md)) |
| `evaluate DATASET` | avaliação com splits, eixos separados, proveniência e verificação do registro ([protocolo](docs/releases/v0.8/EVAL_PROTOCOL.md)) |

No Windows, passe arquivos em vez de usar pipe no PowerShell 5.1 (ele troca acentos por `?`).

## Casos de uso

| Situação | Como o VozNativa trata |
|---|---|
| e-mail ou mensagem que já está boa | `NO_CHANGE` sem chamar o modelo |
| rascunho corporativo cheio de fórmulas | corta a fórmula, mantém valores e compromissos |
| e-mail que deve virar WhatsApp | destino explícito: o modelo não pode responder `NO_CHANGE` sem atender ao destino |
| texto técnico, jurídico ou acadêmico | termos do domínio preservados; modalidade e condições checadas |
| romance, conto ou texto antigo | edição só local; grafia antiga não é erro nem PT-PT; verso não é reescrito sem pedido |
| documento com código e tabelas | blocos protegidos nunca chegam ao modelo |
| chat informal | gíria do autor mantida; gíria nova nunca acrescentada |

## Segurança e limites

- **Preservação semântica é verificada, não garantida.** Os gates são determinísticos e conservadores. Não detectam pronomes trocados nem todo antônimo. Ação perdida aparece quando o verbo some e sobra um verbo leve (`predicate_missing`). Troca por outro verbo pleno vira sinal de revisão (`event_changed`) só quando os dois verbos estão em classes de evento listadas e diferentes ("assinou" → "recebeu"); fora das classes é só informativa (`predicate_replaced`). Qualificador operacional apagado ou trocado, fato que virou intenção ou pedido e mudança de aspecto também viram sinal de revisão, a partir de listas pequenas e autorais ([v0.9](docs/releases/v0.9/SEMANTICS.md)). Sem juiz, o melhor estado é `unverified`.
- **Juiz LLM não é revisão humana.** Só uma revisão assinada (`voznativa review`, terminal interativo) resolve `review_required`; assinatura com a chave local prova integridade, não identidade nem independência.
- **Providers externos recebem o texto.** O VozNativa não envia nada a terceiros sem `--cmd`/`--emulate`; os relatórios guardam hashes, não o texto.
- **Detectores de IA.** O projeto não promete indetectabilidade nem atribui autoria humana; o benchmark de detectores mede, não otimiza.
- **Marca d'água estatística.** `integrity` trata caracteres; não detecta, não remove e não certifica ausência de marca d'água.
- **Corpora** são evidência, não regra: a política por operação impede exportar ou enviar a modelos textos cujos direitos não estão claros.

## Evidência e testes

| Instrumento | Resultado nesta versão | Onde |
|---|---|---|
| Suíte unittest e gates locais | PASS na v0.10.0; contagens por revisão e plataforma em [`docs/releases/v0.10/RELEASE_QUALIFICATION.md`](docs/releases/v0.10/RELEASE_QUALIFICATION.md) | `python scripts/qualify.py` |
| Semântica dev + 5 holdouts congelados | 77/77; holdouts sem detecção perdida | `evals/semantic/` |
| `ptbr-bench-v4` (congelado na v0.6) | 22/22 (era 21/22) | `benchmarks/runs/` |
| `ptbr-bench-v5` (fora de distribuição, congelado antes de rodar; 1 dos 36 casos repete um texto de desenvolvimento, ver [vazamento](docs/releases/v0.8/INDEPENDENCE_AND_LEAKAGE.md)) | 1ª execução 34/36; após 2 correções de recall 36/36 | [`docs/releases/v0.7/V07_OOD_BENCHMARK.md`](docs/releases/v0.7/V07_OOD_BENCHMARK.md) |
| Avaliação cruzada em 7 corpora | 0 textos rotulados como chat por engano (eram 22) | [`docs/releases/v0.7/V07_CORPUS_INTEGRATION.md`](docs/releases/v0.7/V07_CORPUS_INTEGRATION.md) |
| Amostra de ações e compromissos perdidos (congelada antes da regra, mesmo autor) | 19/20 riscos sinalizados, 1/18 falso alarme; regressão, não holdout | [`evals/predicates/README.md`](evals/predicates/README.md) |
| Braços com modelo real (mesmo modelo, textos congelados antes) | v0.10: LLM direto alterou 3 de 4 textos bons; engine 0 de 4; contexto aberto sem ganho demonstrado | [`docs/releases/v0.10/EVALUATION.md`](docs/releases/v0.10/EVALUATION.md) |
| Texto real editado (UD Portuguese-GSD, lido localmente) | falsos alarmes de diagnóstico achados e corrigidos; só contagens no repositório | [`docs/releases/v0.10/SOURCES_AND_CORPORA.md`](docs/releases/v0.10/SOURCES_AND_CORPORA.md) |
| Revisão humana cega, holdout independente, detectores reais | NOT_RUN | [`docs/releases/v0.10/RELEASE_QUALIFICATION.md`](docs/releases/v0.10/RELEASE_QUALIFICATION.md) |

Casos, regras e runners foram escritos pelo mesmo agente de desenvolvimento: os números mostram conformidade com a especificação, não qualidade percebida por leitores.

## Roadmap

O que cada versão entregou e o que está aberto: [`ROADMAP.md`](ROADMAP.md). A rodada v0.8 está em [`docs/releases/v0.8/EXECUTION_STATE.md`](docs/releases/v0.8/EXECUTION_STATE.md). Abertos: revisão humana real, braços com modelo real (aguardando autorização), correferência, evento diferente sem relação lexical, pilotos de normas com fontes verificadas por hash.

## Perguntas frequentes

**O `rewrite` devolveu o texto igual. Quebrou?** Não necessariamente: `no_change` (nada a mudar) e `returned_original` (nenhuma candidata segura) são desfechos honestos. Leia `reason`. Use `--force` para chamar o modelo mesmo sem achados.

**`provider_error` com "No such file"?** O provider roda num diretório temporário vazio; use caminho absoluto no `--cmd`.

**Acentos viraram `?`.** Pipe do PowerShell 5.1; passe o arquivo como argumento.

**Por que `needs_judgment` e não `accepted`?** Gates determinísticos não provam equivalência. Rode com `--judge-cmd` ou peça uma revisão humana assinada.

## Documentação

Índice por público: [`docs/README.md`](docs/README.md). Guias: [instalar](docs/guide/INSTALL.md), [primeiros passos](docs/guide/QUICKSTART.md), [CLI](docs/guide/CLI.md), [Agent Skill](docs/guide/AGENT_SKILL.md) (modo conduzido por agente), [problemas comuns](docs/guide/TROUBLESHOOTING.md). Arquitetura vigente: [`docs/releases/v0.8/ARCHITECTURE.md`](docs/releases/v0.8/ARCHITECTURE.md). Mudanças: [`CHANGELOG.md`](CHANGELOG.md).

## Desenvolvimento

```bash
python -m pip install -e . build
python scripts/qualify.py            # todos os gates locais; exit 0 PASS, 1 FAIL, 3 incompleto
python -m unittest discover -s evals -p "test_*.py"
```

Toda correção de comportamento entra com teste de regressão e, quando há detector novo, controle de falso positivo. Suítes e benchmarks congelados não são editados; um oráculo errado vira suíte nova. A CI do GitHub roda só por disparo manual, no fechamento de cada rodada. Regras de engenharia: [`docs/engineering/ENGINEERING_PROFILE.md`](docs/engineering/ENGINEERING_PROFILE.md).

## Licença

MIT ([`LICENSE`](LICENSE)) para o código, a documentação, os exemplos e os dados originais do VozNativa. Corpora, modelos e dados derivados de terceiros mantêm suas licenças ([`docs/policy/LICENSING.md`](docs/policy/LICENSING.md)); nenhum texto de corpus é distribuído neste repositório. Projetos e fontes estudados: [`docs/research/RESEARCH_LOG.md`](docs/research/RESEARCH_LOG.md).

# Auditoria retrospectiva da v0.11.0

Documento canônico da auditoria pedida nos adendos de 07/12/2026: metodologia, arquitetura agent-led e auditoria integral do VozNativa herdado. **Em andamento.** Cada seção diz o que foi examinado e com que tipo de evidência; nada aqui vale como auditoria integral enquanto o [manifesto de cobertura](#manifesto-de-cobertura) tiver itens `NOT_EXAMINED`.

Tipos de evidência, sempre separados: **estática** (leitura de código e dados), **semântica** (leitura do que um teste ou sinal realmente decide), **determinística** (execução de testes e replays), **probabilística** (modelo gerando, com repetições), **dogfood real** (ferramentas instaladas), **independente** (juiz de outro fornecedor; revisão humana continua `NOT_RUN`).

## Princípio

O VozNativa é agent-led: o agente interpreta o pedido, decide, escreve e reconhece limites; o motor determinístico complementa esse julgamento com contratos, invariantes e sinais verificáveis, e não o substitui. Heurística só entra fundamentada, qualificada, proporcional, contestável e com evidência de benefício. Um sinal que bloqueia precisa mostrar a evidência que o motivou; sem isso, ninguém pode contestá-lo.

## Método por tipo de capacidade

| Natureza | Exemplos | Método | Critério de promoção |
|---|---|---|---|
| Determinística (contrato, invariante, parser, integração, privacidade) | `provider-env`, registro por tentativa, contrato do corpus privado, `plan --mode` como contrato da CLI | TDD (vermelho → verde → refatorar), mutação, propriedades | teste vermelho reproduzido antes; mutante morto |
| Híbrida (sinal determinístico que o agente ou o juiz interpreta) | `nos_agreement`, sinais de correferência e de marcadores no `compare` | testes comportamentais (CheckList: MFT, invariância, direcional), controles contrastantes, replay em pares reais, precisão rotulada por juiz independente | zero alarme novo em pares reais e precisão medida; sem isso: "capacidade funcional, benefício não demonstrado" |
| Probabilística (qualidade da reescrita, decisão de editar, voz) | Skill no host, engine com modelo | eval por resultado com eixos separados (fidelidade, pedido, naturalidade, voz, língua), repetições, braços comparáveis, ablação, juiz de outro fornecedor com âncoras de calibração e duas ordens, holdout não tocado | diferença entre braços acima da variação entre repetições e juiz calibrado; nunca correspondência textual exata |

Conjuntos separados: **desenvolvimento** (T01–T12 da v0.10.5, já vistos; agora também regressão), **regressão** (casos congelados do CP0, `evals/v011/diagnose_cases.json`), **holdout prospectivo interno** (P01–P10, `evals/v011/prospective_tasks.json`, congelado no commit `0c883f7` antes de qualquer execução; escolhido pelo agente desenvolvedor, portanto **não independente**), **holdouts históricos** (H01–H06 e P01–P10 da v0.10.5: não reabertos para ajuste), **holdout de terceiros** (`NOT_RUN`: não há terceiro nesta rodada).

## Manifesto de cobertura

Inventário de `git ls-files` (script fora do repositório, reproduzível). **Correção:** uma versão anterior deste documento dizia "880 arquivos"; o inventário rodou em `f9b54d8` e contou **910**, que é o total da tabela abaixo. Contagens por SHA: 899 arquivos rastreados na base v0.10.5 (`52395e1`), 910 no CP0 (`f9b54d8`, depois do merge dos PRs #5 e #6) e 923 em `0c883f7`; entre a base e `0c883f7`, 24 arquivos novos e 12 modificados. A tabela descreve `f9b54d8`; os novos desta rodada são os `test_v011_*`, `scripts/v011_*`, `voznativa/corpus/private.py` e os documentos desta pasta.

| Categoria | Arquivos | Estado nesta rodada |
|---|---|---|
| Código de produto (`voznativa/**/*.py`) | 68 (18.177 linhas; 301 usos de regex; 410 conjuntos ou listas fixas) | **parcial**: examinados `compare`, `planner`, `engine` (laço e juiz), `diagnose` (concordância), `providers` (ambiente), `router` (cabeçalho e contrato), `corpus/private`; demais `NOT_EXAMINED` |
| Dados de produto (`voznativa/data/**`) | 58 | `NOT_EXAMINED` (marcadores, padrões, gírias, packs regionais) |
| Testes (`evals/test_*.py`) | 113 | **parcial**: os `test_v011_*` desta rodada e os afetados por mudança de contrato; nos herdados, varredura mecânica de oráculos fracos em todos (asserção ausente, tautologia, exceção engolida, `>= 0`, `all()` vazio medido em execução) e mutantes em `blind` (A-25); leitura semântica arquivo a arquivo dos herdados `NOT_EXAMINED` |
| Dados de avaliação (`evals/**` exceto testes) | 375 | **parcial**: `evals/v0105` (tarefas, manifesto, Observatory) usado no replay; demais `NOT_EXAMINED` |
| Benchmarks | 30 | `NOT_EXAMINED` |
| Scripts | 84 | **parcial**: harness live, juiz, qualify, privacy gate, referência da CLI |
| Documentação viva | 63 | **parcial**: `SKILL.md`, guia da CLI, guia da Skill |
| Registros históricos (`docs/releases/**`) | 92 | preservados como registro; lidos os da v0.10.5 que a v0.11 herda |
| Gerados (Observatory) | 7 | a regenerar no CP12 |
| Outros (raiz, plugin, workflow) | 20 | workflow: só `workflow_dispatch` (conferido antes do push) |

Módulos sem nenhum teste que os importe diretamente: `features`, `numerals`, `corpus/prepare`, `corpus/verify`, `__main__`. **Correção (A-20, medido):** uma versão anterior deste parágrafo dizia que `corpus/prepare` e `corpus/verify` eram cobertos indiretamente por `test_corpus_cli`; a cobertura por módulo (`coverage run --branch` da suíte inteira, árvore dedicada em `55a482f`) mostrou **0%** nos dois: `test_corpus_cli` só testa o nome do arquivo de execução. `features` (96%) e `numerals` (97%) são de fato cobertos por `profile`, `drift` e `spans`; `__main__` (0%) e a `cli` (57%) são exercitados sobretudo por subprocesso, que a medição em processo não conta. Total do produto: 87,8% das linhas. Cobertura de linha não é cobertura semântica.

## Achados e decisões

| # | Componente | Achado | Evidência | Decisão |
|---|---|---|---|---|
| A-01 | `planner` + `rewrite-prompt` + engine | O plano ignorava o modo declarado e mandava "manter" num pedido de reescrita; depois, o modo chegava só ao `plan` | dados reais da v0.10.5 (pedido 2,69 × 3,62 com e sem `plan`); leitura dos chamadores | **IMPROVE** (feito): `--mode` em todos os caminhos; `authority` `required`/`permitted`. Sessão real (T08, v0.11): o agente escolheu `--mode POLISH` sozinho. Excesso de intervenção: medir na campanha |
| A-02 | `compare` → engine | Todo achado `major` leva a `review_required`, e o engine **não** consulta o juiz nesse estado: cada um dos ~30 sinais heurísticos funciona como veto | leitura de `engine._rewrite` e `_judge_votes` (estática); replay do gate atual em 127 saídas reais da v0.10.5: só 15% sem achado bloqueante, 60 `review_required`, 48 `fail` (determinística) | **INVESTIGATE → DELEGATE_TO_AGENT** se a precisão rotulada confirmar: sinal que não é violação objetiva vira pergunta contextual ao juiz; `critical` continua bloqueando. Rotulagem por juiz de outro fornecedor em andamento |
| A-03 | `compare`: `possible_addition` / `possible_omission` | Os dois códigos mais frequentes entre os bloqueantes (168 e 128 ocorrências nas 127 saídas); disparam em tarefas de clarear e adaptar, onde acrescentar explicação é o pedido | replay (determinística); sessão real T08 em que o agente relatou "as ferramentas de verificação exigiram manter quase toda a estrutura" (dogfood) | **INVESTIGATE** (precisão rotulada); candidato a pergunta contextual com o pedido no prompt do juiz |
| A-04 | `compare`: sinais por contagem de marcadores | `causality_changed` (27 de 34), `negation_changed` (15 de 30), `quantifier_changed` (19 de 47), `condition_changed`, `aspect_changed`, `modality_changed`, `attribution_changed`, `relation_invented` (12 de 12) e `tense_changed` (sem frase do candidato) saem frequentemente com `location: null`: só "removido (17 → 16)", sem dizer onde | replay com descrição de evidência (determinística) | **IMPROVE** (feito, V011-GAP-06): sem `location`, o achado ganha `where` com as frases que contêm o marcador (no original quando sai, na candidata quando entra). Só evidência: severidade e estado não mudam (replay: 48 `fail`, 60 `review_required`, 19 sem achado, iguais a antes). Restam sem frase `relation_invented` (12 de 12) e `relation_changed`; os `span_*` trazem o próprio valor |
| A-05 | `compare`: correferência (novos na v0.11) | 0 disparo nas 127 reescritas reais; 0 alarme novo em 65 pares versionados | replay (determinística) | **KEEP** (não aumentam o conservadorismo medido); continuar contando nas campanhas |
| A-06 | `diagnose`: `nos_agreement` | Regex com lista fechada de verbos, criada a partir de dois casos; sugestão, nunca `auto_fix` | estática; 8 controles; P10 do conjunto prospectivo usa "nós entra", fora da lista, de propósito | **INVESTIGATE**: comparar agente com e sem o sinal (Skill 0.10.5 × 0.11 em P09/P10); não ampliar a lista para passar caso novo |
| A-07 | `router` | Inferência por pistas de superfície, mas pista explícita sempre vence e o resultado é `unknown` quando a evidência é fraca | estática | **KEEP_DETERMINISTIC** (abstém em vez de adivinhar); falta medir a taxa de `unknown` em texto real |
| A-08 | `providers` | `minimal` como padrão quebrou a codificação de modelo em Python sob `PYTHONUTF8=1` | `qualify` (determinística) | **KEEP_DETERMINISTIC** + correção (V011-GAP-04) |
| A-09 | Harness de avaliação | O primeiro rótulo do gate mostrou "unclear" para omissões porque o **script de rotulagem** só lia `location`; a evidência estava em outros campos. Rótulos descartados, script corrigido e execução refeita | inspeção dos campos (determinística) | registro de erro do próprio instrumento; nenhuma conclusão usou os rótulos descartados |
| A-11 | `compare`: `negation_changed` e `polarity_flipped` críticos | Os 15 alertas críticos de negação rotulados eram todos reformulação: negação levada por divisão de frase à frase nova, predicado implicitamente negativo explicitado ("obstam" → "não deixam", "desaconselharem" → "não recomendarem"), exceptiva ("não … senão" → "apenas"), dupla negação resolvida, negação dentro de glosa ("ou seja, não cabe mais recurso") | rótulos A-02; replay; controle de negação plantada em 112 saídas reais | **IMPROVE** (feito, V011-GAP-11): esses casos ficam `major` com `rewording`, e o juiz responde; flip em palavra que as duas frases mantêm continua `critical`. Ver seção A-11 |
| A-12 | CLI `rewrite --mode PROOFREAD` + `planner` | Erro formal confirmado sem correção determinística ("nós vai" num e-mail) não entrava no plano e o PROOFREAD respondia "no authorised formal fix" sem chamar o modelo | conjunto prospectivo congelado (P10: engine `no_change` nas 2 repetições, nas duas versões) | **DELEGATE_TO_AGENT** (feito, V011-GAP-12): o erro vai ao escritor configurado com o plano PROOFREAD; sem escritor, `pending_formal_errors` |
| A-13 | `diagnose` + `router`: registro desconhecido | Com gênero `unknown`, tipos que dependem de registro (`plural_agreement`, `existential_haver`, `nos_agreement`…) são tratados como texto formal: "Oi, gente! Nós vai chegar umas oito, tá?" sai `ERROR_CONFIRMED` | controle sintético; leitura de `diagnose` (`informal` só por gênero `whatsapp`/`social`, registro ou abreviações de internet) | **INVESTIGATE** (V011-GAP-13, OPEN): não ajustar a heurística em cima do item prospectivo P09; o caminho é o agente/rota declarar o registro |
| A-14 | `compare`: correção de concordância | "nós vai enviar" → "nós vamos enviar" gera `commitment_changed` ("vamos" lido como compromisso) e `tense_changed` ("vamos" também é subjuntivo): dois `major` falsos numa correção pedida | teste `test_v011_proofread_delegation` | **KEEP** com juiz (A-02 transforma em pergunta contextual); sem juiz, `needs_review` é o resultado honesto. Registrado |
| A-15 | Testes herdados e desta rodada | Assertiva (estático) achou 1 `WEAK_ORACLE`: `test_v011_private_corpus::test_deterministic` só comparava duas chamadas no mesmo processo, e a fixture usava `hash()` (aleatório por processo) | dogfood Assertiva 1.2.0; mutante `_bucket` com `hash()` | **IMPROVE** (feito): reprodutibilidade entre processos com `PYTHONHASHSEED` diferentes e semente diferente muda a partição; o teste novo mata o mutante, o antigo não |
| A-17 | `judge.prompt` no engine | O juiz no laço julga equivalência sem ver o pedido; numa adaptação que condensa (post de 60 palavras), rejeita as omissões que o pedido exige. O próprio texto do bloco de alertas fala em "depende do pedido", que o juiz não recebe | campanha prospectiva, P08: engine sem juiz entrega (pedido 4,8), engine com juiz devolve o original nas 2 execuções | **IMPROVE** (próximo passo): o pedido e o destino vão ao juiz; omissão exigida pelo destino não reprova; fato mantido continua tendo de ser fiel |
| A-18 | Skill v0.11 | Mais erro crítico julgado que a v0.10.5 no conjunto prospectivo (35% × 18%), concentrado em P07 (pedido contraditório) e P03 | campanha prospectiva | **INVESTIGATE**: mais repetições em P03/P07 e ablação com e sem `--mode` antes de qualquer conclusão |
| A-19 | `compare._span_issues` | `span_missing`/`span_added` críticos disparam também quando só a **forma** muda: fala passada do travessão para aspas, numeral romano escrito em algarismos, nome trocado pela sigla, grafia histórica de nome atualizada. Precisão medida (A-02): 0,06 e 0,00 | rótulos do juiz nas 108 saídas de desenvolvimento | **FIXED (mecanismo)**: classes de forma com `rewording` (ver seção abaixo); mudança de conteúdo continua `critical` |
| A-20 | `corpus/prepare`, `corpus/verify` | 0% de cobertura: a escada de status das fontes (catalogada → fonte verificada → acesso verificado → conector pronto) não tinha teste; o manifesto afirmava cobertura indireta que não existia | `coverage` por módulo | **FIXED**: `evals/test_v011_corpus_ladder.py` (19 testes, rede substituída por dublês; 7 mutantes do critério de promoção, todos mortos) |
| A-21 | instrumentos de medição (replay de rótulos, rotulagem) | (1) o replay juntava o n-ésimo alerta de um código ao n-ésimo rótulo e pulava `info`: um rebaixamento deslocava rótulos para outros alertas (achado ao medir A-19); (2) a rotulagem tinha teto de 12 alertas por saída e não registrava o que ficou de fora: 20 das 120 saídas truncadas, 114 alertas nunca rotulados; (3) os rótulos não tinham identificador do alerta, só código e severidade | controles do próprio instrumento | **FIXED**: `scripts/v011_label_replay.py` junta por impressão digital estável (código + âncoras; sem posição, severidade ou números da mensagem; ocorrência para repetidos), reconstrói as impressões dos rótulos antigos só quando a versão que rotulou produz exatamente a mesma sequência (120 de 120; controle negativo com o código atual: 22 recusadas) e relata integridade (rótulo sumido, alerta novo, realocado, truncado, sem resposta). `evals/test_v011_label_replay.py`, 11 controles. A rotulagem passa a gravar impressão, mensagem e total |
| A-22 | `compare` (negação, citação) | Contraste do mantenedor: "Não, espere." → "Não espere." (resposta → ordem negativa) não gerava alerta nenhum fora de citação, na v0.10.5 e nesta rodada; a chave de citação dobra acentos, e "já é dia" → "ja e dia" entre aspas também passava sem alerta | sondagem por pares contrastivos | **FIXED**: `negation_role_changed` (`major`: acrescentar a vírgula que faltava também pode ser a correção certa) e `quote_form_changed` (`major`); `evals/test_v011_negation_role.py`. 0 disparos nas 288 saídas reais (sem falso alarme na amostra, e sem evidência positiva fora dos pares). Limite registrado: antônimo lexical ("ignorou" → "seguiu") continua só com `predicate_replaced` `info`; fica para o juiz, não para lista de antônimos |
| A-23 | `engine._judge_request` (omissão autorizada) | A regra de V011-GAP-15 autorizava `omitted_by_request` com **qualquer** pedido, modo ADAPT ou destino: "corrija a gramática", PROOFREAD com pedido e mudança só de registro também abriam a porta para omitir | auditoria pedida pelo mantenedor; controles de resposta conhecida com modelos reais | **FIXED** (híbrido, ver seção): contrato de modo determinístico + leitura do pedido pelo juiz com trecho citado e verificado + candidata de fato mais curta |
| A-24 | `cli._mode_result`, `engine._rewrite`, `task_context.parse_pairs` | Pedido explícito não lido: em PROOFREAD, sem erro formal, "Atualize a ortografia" voltava sem mudança (P01); no engine, plano sem achado encerrava sem chamar o redator mesmo com pedido. E `--attr pedido=...` com vírgulas virava lista de fragmentos (P08 chegou assim ao juiz; mais de 8 vírgulas recusavam o pedido) | campanha prospectiva P01; teste | **FIXED** (V011-GAP-20): com pedido e redator, o redator lê o pedido (pode responder NO_CHANGE); sem redator, `request_not_read` diz que o pedido ficou sem leitura; `pedido` é texto livre |
| A-25 | testes (`test_blind_review`, `test_v011_plan_mode`) | (1) a revisão cega humana depende de lado e ordem aleatórios, e nenhum teste mostrava nenhum dos dois: os mutantes "sempre o mesmo braço em A" e "sem embaralhar" passavam em todos os testes que importam `blind`; (2) um teste desta rodada afirmava `findings_ignored >= 0`, sempre verdadeiro | varredura AST de oráculos fracos + mutantes | **FIXED**: dois testes novos matam os dois mutantes; o `>= 0` virou igualdade com a contagem sem modo. A varredura de `all()` possivelmente vazio (20 candidatos em expressões) foi medida em execução com `all` instrumentado (controle positivo plantado detectado): nenhum vazio em 239 testes |
| A-26 | `compare` + engine (condensação pedida) | Num telegrama denso de datas e ordinais, "nota de até 50 palavras, mantendo os números e as datas que couberem" não tinha caminho: toda candidata reprovava só por `span_missing` crítico (8 por tentativa) e o juiz, que já sabe aceitar omissão autorizada (A-23), nunca via a candidata. P08 só passava quando a candidata, por acaso, mantinha todos os números | prospectiva P11 (nova, congelada antes da execução): engine e engine com juiz devolveram o original nas 4 execuções | **FIXED** (V011-GAP-22, híbrido): ver seção "Condensação pedida e o gate" |
| A-27 | bateria de mutantes críticos (contrato de aceitação) | (1) A primeira execução da bateria foi **inválida**: a cópia da árvore não tinha todos os arquivos e cada mutante "morria" com 138 erros de ambiente; descartada. (2) Refeita em worktree git limpo com baseline verde: o mutante "`fail` pode ser revertido por julgamento" **sobreviveu** à suíte inteira | `run_mut2.py`: baseline `OK` (1411), cada mutante com 1 ocorrência, aplicado e restaurado verificados por `git diff`, falhas registradas por nome com a exceção | **FIXED** (V011-GAP-23): teste novo mata o sobrevivente por 6 asserções de estado; ver seção |
| A-28 | extração do JSON do juiz (engine e harness) | `re.search(r"\{.*\}")` ia do primeiro "{" ao **último** "}": um objeto seguido de observação com chaves, ou de um segundo objeto, virava JSON inválido. No engine falhava fechado (o voto era pedido de novo); no harness, derrubou os controles com Haiku, e o processo saiu com código 0 porque o comando encadeava `; tail` | resposta real do Haiku ("Extra data") | **FIXED**: lê um objeto a partir do primeiro "{"; texto depois dele é reparo registrado; dois objetos são resposta ambígua e são recusados, nunca escolhidos (`evals/test_v011_judge_json.py`, 8 testes, 2 vermelhos antes). Os controles passaram a registrar o código de saída real |
| A-29 | `compare._moved_signal_issues` (marcador "movido") | Corrigir só a pontuação dos diálogos ("- E porque não ia? deu-lhe" → "— E porque não ia? — deu-lhe") reprovava como `causality_moved` e `negation_moved` críticos: com travessão a frase é cortada depois do "?", o alinhamento desloca e os marcadores "caem" numa frase do parágrafo anterior. Mesmas palavras, mesma ordem, nas 6 saídas | prospectiva P13: 6 de 6 saídas que fizeram a tarefa (modelo direto, Skill 0.10.5 e 0.11) com `fail` | **FIXED** (V011-GAP-24): ver seção "Movimento só de limite de frase" |
| A-16 | Harness do dogfood | O `assertiva audit --execute` abortou com violação de somente-leitura porque o **agente desenvolvedor** importou código da mesma árvore durante a medição (`__pycache__`) | mensagem do Assertiva | registro de erro do próprio procedimento; refeito numa árvore dedicada que ninguém toca |

## Privacy gate sob controles sintéticos (A-10)

Até aqui o gate rodou sem documento privado nem lista de termos (não há corpus privado nesta rodada): um `PASS` assim só cobre credenciais, caminhos pessoais e e-mails, não prova privacidade. Para medir o que ele pega, 17 controles sintéticos (documento fictício, um commit por variante num clone descartável, fora do repositório):

| Controle | Antes | Depois |
|---|---|---|
| trecho literal; trecho com quebra de linha; trecho em JSON com e sem escape (log, prévia de tentativa); trecho adicionado e removido no commit seguinte; trecho só na mensagem de commit | pego (`private_5grams`) | pego |
| termo da lista; caminho pessoal; e-mail; credencial | pego | pego |
| texto sem relação (controle negativo) | `PASS` | `PASS` |
| CPF, CNPJ, telefone com DDD | **não pego** | pego (`personal_ids`, só a contagem) |
| documento inteiro em base64 | **não pego** | pego (trechos base64 longos são decodificados e varridos) |
| identificador com hífen (`LT-…-B`) | não pego no repositório real | pego quando o número não existe na base; o gate ignora token que já está na base (troca de sensibilidade por ruído, documentada) |
| nome de pessoa sem lista de termos | **não pego** | não pego: limite; nomes só com `--terms-file` |
| paráfrase leve | **não pego** | não pego: limite da sobreposição de 5 palavras |
| sha256 do documento | não pego | não pego: impressão digital, risco baixo; registrado |

Testes: `evals/test_v011_privacy_gate_controls.py` (vermelho antes: 3 de 6; padrões montados em tempo de execução para o próprio arquivo não carregar nenhum).

**Varredura da árvore inteira (`--tree`).** Os achados são fixtures de teste de redação (credenciais falsas, caminhos e e-mails de exemplo), já publicados e esperados, e um achado real antigo: 5 logs de integração de 19–20/10 (`evals/integration/2026101*`) trazem o caminho de extensões do VS Code sob a pasta do usuário `rafael` da máquina que os gerou. Sensibilidade baixa (o nome já é público como autor), mas é caminho pessoal real em histórico publicado. Reescrever histórico é proibido nesta rodada, e alterar evidência histórica cabe ao mantenedor: **pendente de decisão** (redigir em commit novo; o histórico mantém o original).

Limites que continuam: o gate não vê o que vai a um provider (isso é papel do contrato do corpus privado, `SEND_EXTERNAL`, e do `provider-env`), nem arquivos binários (`.docx`, imagens) no diff; nenhum corpus privado real existiu nesta rodada para testar o caminho ponta a ponta.

## Precisão dos sinais do gate (A-02, medição)

120 candidatas reais da v0.10.5 com achado `critical`/`major` (711 alertas), rotuladas por juiz de outro fornecedor (`codex exec`, modelo observado `gpt-6.2-sol`, esforço `medium`), com o pedido, o original, a candidata e toda a evidência que o gate anexou (`scripts/v011_gate_labels.py`). **Calibração:** nos alertas das candidatas quebradas de propósito (`A9_broken`), 24 de 25 voltaram `violation`. **Conferência do agente desenvolvedor** (não é revisão humana): 6 alertas `critical` rotulados `acceptable`, sorteados; nos 6 a leitura concorda com o juiz (negação que passou para a frase seguinte, "IV" → "4", "não possa mais ser recorrida" explicando "trânsito em julgado", contagem "dois" mantida por enumeração).

| Código | Severidade | n | violation | contextual | acceptable | Precisão (violation) |
|---|---|---|---|---|---|---|
| `possible_addition` | major | 111 | 26 | 19 | 66 | 0,23 |
| `possible_omission` | major | 78 | 25 | 13 | 40 | 0,32 |
| `condition_changed` | major | 67 | 7 | 6 | 54 | 0,10 |
| `role_or_order_swapped` | major | 61 | 3 | 0 | 58 | 0,05 |
| `quantifier_changed` | major | 47 | 12 | 2 | 33 | 0,26 |
| `aspect_changed` | major | 45 | 5 | 11 | 29 | 0,11 |
| `span_missing` | critical | 33 | 2 | 16 | 15 | 0,06 |
| `causality_changed` | major | 32 | 7 | 4 | 21 | 0,22 |
| `predicate_missing` | major | 26 | 0 | 0 | 26 | 0,00 |
| `tense_changed` | major | 22 | 1 | 1 | 20 | 0,05 |
| `span_added` | critical | 18 | 0 | 6 | 12 | 0,00 |
| `modality_changed` | critical | 17 | 9 | 0 | 8 | 0,53 |
| `modality_changed` | major | 16 | 8 | 3 | 5 | 0,50 |
| `negation_changed` | critical | 15 | 0 | 1 | 14 | 0,00 |
| `negation_changed` | major | 15 | 4 | 0 | 11 | 0,27 |
| demais 14 famílias | — | 108 | 8 | 13 | 87 | 0,07 |
| **Total** | | 711 | 117 | 95 | 499 | 0,16 |

Leitura: **severidade não é precisão.** `negation_changed` e `span_added` críticos tiveram 0 violação confirmada nesta amostra; `modality_changed` é a única família crítica com precisão razoável. Os mais frequentes (`possible_addition`, `possible_omission`) acertam um terço ou menos, e quase metade quando se soma o contextual. Famílias com 0 ou quase 0 violação em dezenas de alertas (`predicate_missing`, `role_or_order_swapped`, `relation_invented`, `span_repeated`, `qualifier_added`) bloqueiam reescritas válidas sem proteger nada nesta amostra. Limites: um juiz modelo, uma amostra (12 textos, desenvolvimento), saídas de uma geração de modelos; nenhuma revisão humana.

**Decisão A-02 (implementada, V011-GAP-08):** `DELEGATE_TO_AGENT` para achados `major` sem crítico: com juiz disponível, o engine passa a enviar cada alerta como pergunta contextual ao juiz, com a evidência, em vez de devolver `needs_review` sem consultá-lo; sem juiz, nada muda. Achados `critical` continuam bloqueando (invariantes não são enfraquecidos), mas o **mecanismo** das famílias críticas com precisão baixa (`negation_changed`, `span_added`, `span_missing`) fica `IMPROVE`: a contagem global e o alinhamento por similaridade 0,5 tratam como perda uma negação que passou para a frase vizinha. Negação: feito (A-11). `span_added` e `span_missing`: mudanças só de forma feitas (A-19); os críticos restantes dependem de contexto. Na campanha prospectiva, `span_missing` crítico reprovou todas as tentativas do engine em P06 (a medir na reexecução).

## Negação crítica explicada por reformulação (A-11, medição)

Mecanismo novo em `compare` (dados em `markers_pt_br.json`, `comparison.implicit_negation`): (1) a negação que uma divisão de frase leva para uma frase nova sem par no original conta para a frase de onde saiu (a frase nova vai para o vizinho cujo original tem mais palavras em comum); (2) uma mudança localizada de negação vira `major` com `rewording` quando a frase troca um predicado implicitamente negativo pela negação explícita ou o contrário (classe linguística: implicativos negativos e predicados inerentemente negativos, mais os polos negativos já existentes em `polarity_antonyms`), resolve uma dupla negação ("não ignoro" → "sei"), troca exceptiva por restritivo ("não … senão" → "apenas") ou põe a negação nova dentro de glosa ("ou seja", "isto é"); (3) `polarity_flipped` entre polos **complementares** com negação colada ("proibiu" → "não permitiu") também vira `major`; pares escalares ("aumentou" → "não diminuiu") seguem `critical`. Em todos, a negação acrescentada ou retirada de uma palavra que as duas frases mantêm ("não duráveis" → "duráveis") continua `critical`, o que for que a frase tenha trocado além disso.

| Medição | Antes (`a274af9`) | Depois |
|---|---|---|
| `negation_changed` crítico nas 108 saídas rotuladas (sem âncoras) | 15 (0 violação, 1 contextual, 14 aceitável) | 0 |
| `negation_changed` com rótulo `violation` | 4 (`major`) | 4 (`major`, alerta mantido) |
| Estado das 108 saídas | 48 `fail` | 42 `fail`, 6 `review_required` (vão ao juiz) |
| Negação plantada (remover um "não" ou pôr um antes de verbo finito) em 112 saídas reais: alerta crítico novo | 72 | 81 (nenhum caso perdido) |
| Negação plantada nos 19 originais (12 de desenvolvimento, 10 prospectivos, quando aplicável) | 18 | 18 |

O controle de negação plantada achou duas versões intermediárias erradas antes do commit: "deixou de passar" → "passa" (cessativo já é marcador de negação, não segunda negação) e "não duráveis" → "duráveis" numa frase que também trocou "caduca" por "perde a validade". As duas viraram teste (`evals/test_v011_negation_rewording.py`, 13 casos, frases sintéticas com membros da classe que não aparecem na campanha; 8 falham no código anterior). Limite: a classe foi identificada a partir desta amostra; a generalização foi verificada só com frases sintéticas e com o controle plantado, não com corpus novo rotulado.

## Span crítico explicado por mudança de forma (A-19, medição)

Os rótulos do juiz para os 51 alertas críticos de span das 108 saídas de desenvolvimento mostraram quatro mecanismos de **forma**, com o conteúdo mantido; `compare._span_forms` os nomeia em `rewording` e muda só a severidade:

| Classe | Exemplo da amostra | Regra | Severidade |
|---|---|---|---|
| `quote_marks_on_source_words` | fala com travessão passada para aspas; termo técnico posto entre aspas | as palavras entre aspas estão no original, na mesma ordem, com os mesmos acentos e a mesma pontuação interna (só a maiúscula inicial e o sinal final podem mudar) | `info`; mesmas palavras com outro acento ou outra vírgula: `major` com `form_differs` |
| `numeral_form` | "capítulo IV" → "capítulo 4" | romano de duas letras ou mais e algarismo com o mesmo valor, pareados um a um | `major` (mesmo valor, outra convenção: "Pio IX" → "Pio 9") |
| `acronym` | "Biblioteca Virtual em Saúde" → "BVS" | as palavras perdidas formam, com as iniciais das maiúsculas do original (conectivos saltados), a sigla que a candidata traz; ou o inverso | `info` se o original define a sigla, senão `major` (pergunta ao juiz) |
| `spelling_variant` | "Annunciada" → "Anunciada", "Siva" → "Shiva" | mesma chave ortográfica: dígrafos históricos (ph, th, rh, sh, y) e letras dobradas simplificados | `major` (escolha editorial para o revisor) |

| Medição (108 saídas, sem âncoras, rótulos do juiz) | Antes (`0c3f164`) | Depois |
|---|---|---|
| `span_added` crítico | 18 (0 violação, 6 contextual, 12 aceitável) | 7 (0 violação, 6 contextual, 1 aceitável); 9 `info` e 2 `major`, todos aceitáveis |
| `span_missing` crítico | 33 (2 violação, 16 contextual, 15 aceitável) | 25 (2 violação, 15 contextual, 8 aceitável); 8 `major`, nenhum violação |
| Alerta rotulado `violation` rebaixado | — | 0 |
| Estado das saídas | 42 `fail` | 35 `fail`, 13 `review_required` |
| Mudança de conteúdo plantada nos originais (palavra trocada dentro de citação, citação removida, nome trocado, sigla alterada, número alterado, citação inventada, romano trocado por outro valor): alerta crítico | 91 de 115 | 91 de 115 (nenhum perdido) |

**Revisão das próprias regras (contraste).** A primeira versão (commit `261f2be`) comparava a citação só pelas palavras, sem acento e sem pontuação, e por isso rebaixava a `info` "Não, espere." → "Não espere." (resposta e pedido → ordem de não esperar) e "Vamos comer, crianças!" → "Vamos comer crianças!"; o alerta de negação salvou o primeiro caso por acaso. Corrigido no commit seguinte: só a igualdade com acentos e pontuação interna vira `info`; o resto vira pergunta. A sondagem achou também um defeito **anterior** a esta rodada: a chave de citação em `spans._key` dobra acentos, de modo que "já é dia" → "ja e dia" dentro de aspas não gerava alerta nenhum ("é" verbo, "e" conjunção); agora gera `quote_form_changed` (`major`). O numeral passou de `info` a `major`: mesmo valor não prova a mesma convenção ("Pio IX"). `spelling_variant` nunca desce abaixo de `major`, porque a chave ortográfica junta nomes distintos ("Mara"/"Marra"); quem decide é o juiz ou a pessoa.

**Ablação por classe** (saídas que deixam de reprovar só por ela, nas 108): aspas 2 (9 alertas, todos aceitáveis), grafia 4 (4 alertas: 3 aceitáveis, 1 contextual), sigla 1 (2 aceitáveis), numeral 1 junto com aspas (4 aceitáveis); as outras 6 saídas liberadas vêm de A-11. Alternativa agent-led pura (todo span crítico como pergunta ao juiz, sem classe determinística): as mesmas 51 perguntas foram de fato respondidas pelo juiz na rotulagem e acertaram as 2 violações, mas tirariam do gate o invariante que bloqueia sem juiz e custariam uma chamada por alerta; a escolha é híbrida: a classe só rebaixa quando a forma é verificável e devolve a pergunta quando não é.

**Medição revalidada pelo instrumento corrigido (A-21):** o replay por impressão digital reproduz, nas três versões (`2c265ac`, `0c3f164`, atual), 48 → 42 → 35 `fail` e as tabelas de negação e span acima, sem rótulo perdido; os 6 alertas de negação que ganharam localização em A-11 aparecem como realocados, explicitamente. **Viés de seleção da tabela A-02:** os 114 alertas que o teto deixou sem rótulo (114 de 850, 13%) são quase todos `possible_addition`/`possible_omission` de saídas muito sinalizadas; a precisão dessas duas famílias vale para os 12 primeiros alertas de cada saída, não para todos.

Os 24 não detectados do controle plantado já escapavam antes: nome trocado (20 de 78) e sigla alterada (4 de 8) quando a mesma entidade aparece em outro ponto do texto, porque a verificação de entidade é por presença. Fica registrado como limite do mecanismo, fora desta mudança. Testes: `evals/test_v011_span_forms.py` (13 casos sintéticos, cada classe nos dois sentidos: a mudança de forma e uma mudança de conteúdo do mesmo formato; 4 falham no código anterior). Uma letra só ("V.") não conta como numeral; "Mario" → "Maria" e "Mariana" → "Marina" seguem críticos. O script de replay pulava alertas `info` e desalinhava os rótulos depois de um rebaixamento; foi corrigido antes desta medição (a base não muda). Limite: as classes vieram desta amostra; a generalização foi verificada com frases sintéticas e com o controle plantado, não com corpus novo rotulado. Os críticos restantes (contagens como "dois" com referentes distintos, "Brasil" retirado de "Supremo Tribunal Federal do Brasil", citação reescrita) dependem de contexto e continuam bloqueando.

## Omissão autorizada pelo pedido (A-23, medição)

Um pedido não é, por si, autorização para omitir. A regra anterior (V011-GAP-15) liberava `omitted_by_request` com qualquer pedido, modo ADAPT ou destino. A regra nova tem três partes, nenhuma delas lista de palavras:

1. **Contrato de modo (determinístico, engine):** omissão só pode ser considerada em `ADAPT` ou sem modo declarado, e só com pedido ou destino de gênero/canal. `PRESERVE`, `REVIEW`, `PROOFREAD` e `POLISH` mudam forma, não conteúdo; registro, região, comunidade e público mudam o como, não o quê. Sem autorização, o prompt diz que nada pode ficar de fora e o esquema nem oferece o status.
2. **Leitura do pedido (agent-led, verificável):** o juiz decide se o pedido exige deixar algo de fora e, para cada `omitted_by_request`, copia em `request_basis` o trecho do pedido ou do destino que exige a omissão; `judge.validate` confere que o trecho está no pedido.
3. **Condensação real (determinístico):** a omissão só vale se a candidata tem menos palavras que o original.

Uma omissão recusada fica marcada no claim (`omission_refused`) e volta ao redator como problema; a aceita não volta. O SKILL passou a dizer que encurtar cortando conteúdo é `ADAPT`.

**Controles de resposta conhecida com modelos reais** (`scripts/v011_omission_controls.py`; texto sintético escrito para o controle, nunca um item prospectivo; a mesma candidata, que corta duas frases e mantém as outras literalmente, julgada sob pedidos diferentes; 2 repetições):

| Caso | Codex (`gpt-6.2-sol`) | Haiku |
|---|---|---|
| Condensar ("aviso de até 50 palavras", "três frases para SMS"): omissão aceita | 3 de 4 (1 erro conservador: leu como não pedido) | 4 de 4 |
| Corrigir, atualizar a grafia, mais formal, simplificar para crianças, melhorar sem perder informação, pedido contraditório: omissão lida como não pedida | 12 de 12 | 12 de 12 |
| Condensar com data trocada (fato mantido mudou) | reprovado 2 de 2 | reprovado 2 de 2 |
| "Deixe mais direto" (ambíguo, não pontuado) | não pedido 2 de 2 | não pedido 2 de 2 |

Nenhuma aceitação falsa em 24 controles negativos. A camada determinística (trecho citado, texto mais curto) não precisou recusar nada nesses controles: os dois juízes citaram trecho válido sempre que marcaram omissão pedida; a proteção dela contra um juiz que não cumpra o contrato está nos testes de unidade (`evals/test_v011_judge_request.py`, 17 testes). **Erro do próprio controle:** a primeira versão da candidata reformulava as frases mantidas ("empréstimos vencidos" → "Devoluções"); os dois juízes marcaram essas afirmações como `changed`, corretamente, e nenhum veredito podia ser `equivalent`. A candidata foi refeita com as frases mantidas literais e o controle, rodado de novo; os dados da versão defeituosa ficam fora do resultado. Limites: um texto, 10 pedidos, 2 repetições por juiz; o efeito na campanha real (P08) ainda precisa de reexecução.

## Condensação pedida e o gate (A-26, V011-GAP-22)

P11 (telegrama de 1897, 169 palavras; "nota de até 50 palavras, mantendo os números e as datas que couberem") é uma tarefa **nova**, congelada antes de qualquer execução. As 8 tentativas do engine (com e sem juiz, 2 execuções) reprovaram só por `span_missing` crítico: num texto denso de datas, condensar exige deixar números de fora, e o gate tratava toda ausência como violação comprovada. O juiz, que desde A-23 sabe aceitar uma omissão quando o pedido a autoriza e o trecho citado confere, nunca chegou a ver uma candidata.

Regra nova (`compare(..., omission_allowed=True)`, ligada pelo engine ao mesmo contrato de modo de A-23): numa candidata **mais curta**, a ausência **pura** de um span vira `major` com `rewording="omission_under_request"` e a pergunta "o pedido autoriza deixar este dado de fora?". Continua `critical` quando a candidata acrescenta ou troca qualquer span ("1931" → "1932", "3 anos" → "4 anos", nome novo), quando não é mais curta, e em todo modo que não admite omissão (PROOFREAD, POLISH, REVIEW, PRESERVE). Sem juiz, o resultado é revisão, nunca aceitação; com juiz, cada omissão precisa de `omitted_by_request` com trecho do pedido (`judge.validate`).

| Controle | Resultado |
|---|---|
| Mudança de conteúdo plantada nos originais reais (115: nome trocado, sigla alterada, número alterado, palavra de citação trocada, citação retirada, citação inventada, romano trocado), com `omission_allowed` | primeira versão: 86 de 115 críticos (perdia 3 trocas de entidade do **mesmo tamanho**, em que a palavra nova não é extraída como span e a troca parece omissão); com a regra do texto mais curto: 89 de 115, e as 2 a menos são as citações retiradas, omissão pura que vira pergunta |
| Testes (`evals/test_v011_requested_omission.py`, texto construído, não P11) | 13; vermelhos antes: 8. Guardas que já passavam e continuam: PROOFREAD não relaxa, ADAPT sem pedido não relaxa, juiz que chama a omissão de perda não é contrariado |

Limites: o efeito em P11 ainda não foi medido (exige nova execução); a CLI `compare` usada pela Skill não recebe o modo e continua estrita, de propósito, até haver o mesmo contrato de autorização no fluxo da Skill.

## Movimento só de limite de frase (A-29, V011-GAP-24)

P13 ("Corrija apenas a pontuação dos diálogos, sem trocar nem cortar palavras") também é nova. Todas as saídas que fizeram a tarefa mantêm exatamente as mesmas palavras na mesma ordem, e todas reprovaram por `causality_moved` e `negation_moved` críticos. Causa: com travessão, "— E porque não ia? — deu-lhe" é cortada em duas frases depois do "?"; com hífen e verbo minúsculo, não. O número de frases muda, o alinhamento desloca, e os marcadores "aparecem" numa frase do parágrafo anterior.

Mesmas palavras **não** provam mesmo sentido: "Ele saiu porque chovia. Ela não ficou." → "Ele saiu. Porque chovia, ela não ficou." mantém todas as palavras e muda quem fez o quê. Por isso a regra separa suspeita de prova: com o fluxo de palavras idêntico, o movimento vira `major` com `rewording="boundary_only"` e a pergunta "a causa, a negação ou a condição passou a valer para outra afirmação?"; com qualquer palavra diferente, continua `critical`. O contraste acima continua sinalizado (vai ao juiz ou à pessoa).

| Medição | Resultado |
|---|---|
| 509 saídas reais (Observatório v0.10.5 e as duas campanhas prospectivas) | a regra muda só as 6 saídas de P13 (`fail` → `review_required`); nenhuma outra |
| Testes (`evals/test_v011_boundary_moves.py`, texto construído) | 4; vermelhos antes: 2 |

P13 deixa de ser evidência independente desta regra: foi onde ela nasceu. Fica registrado, sem correção nesta rodada, o defeito de segmentação que a provoca ("? —" seguido de verbo de dizer abre frase nova).

## Bateria de mutantes críticos (A-27)

A primeira bateria desta rodada foi **inválida** e foi descartada: rodou numa cópia da árvore sem todos os arquivos, e cada mutante "morria" com os mesmos 138 erros de ambiente. Refeita (`run_mut2.py`) num worktree git limpo do commit `e6072df`: baseline `OK` (1411 testes, 3 pulados) antes de qualquer mutante; cada mutante com exatamente uma ocorrência, aplicação e restauração conferidas por `git diff`; registro de cada teste que falha, com a exceção, e contagem de erros de importação/arquivo (0 em todos).

| Mutante | Resultado | Teste que matou |
|---|---|---|
| `fail` pode ser revertido por julgamento | **sobreviveu** | nenhum → `test_v011_fail_is_final` (novo) mata por 6 asserções de estado (`review_required`/`human_review_claimed` em vez de `fail`) |
| `same_model`/`unknown` aceitam | morto | `test_v08_judge_relation` (`accepted` ≠ `needs_judgment`) |
| relação declarada aceita | morto | 3 asserções em `test_v0105_relation_evidence` e `test_v010_judge_independence` |
| `unknown` em `ACCEPTING_RELATIONS` | morto | só pelo teste de engine de `test_v08_judge_relation`; o teste de unidade com esse nome tinha o braço negativo confundido (ver leitura semântica) e passou a matá-lo também |
| `added_claims` ignorado | morto | `test_semantic_layer`, `test_v011_judge_request` |
| omissão sem condensação | morto, por `KeyError` no campo de recusa | asserção reescrita para falhar como asserção (`get`) |
| trecho do pedido não conferido | morto | `test_v011_judge_request` (`equivalent` ≠ `uncertain`) |

**Bateria v3 (commit `13b342b`, depois de A-26 a A-29).** Mesmo procedimento, worktree limpo, baseline `OK` (1439 testes, 3 pulados). Os 7 mutantes acima foram repetidos e mais 5 para as regras novas; todos aplicados e restaurados (conferido por `git diff`), 0 erro de ambiente, e cada um morto por teste pertinente, não por efeito colateral:

| Mutante | Falhas | Testes que mataram |
|---|---|---|
| os 7 da tabela acima | 1 a 6 | os mesmos; "`fail` pode ser revertido" agora morre por `test_v011_fail_is_final` (6) |
| GAP-22: omissão rebaixada mesmo com span trocado | 3 | `test_v011_requested_omission` (data trocada, quantidade trocada, nome acrescentado) |
| GAP-22: omissão rebaixada sem candidata mais curta | 1 | `test_v011_requested_omission` (texto de mesmo tamanho) |
| GAP-22: gate relaxado em todo modo | 2 | `test_v011_requested_omission` (caminho do engine: PROOFREAD e ADAPT sem pedido) |
| GAP-24: todo movimento tratado como só de limite | 7 | `test_v011_boundary_moves` (2), `test_v081_moved_groups` (2), `test_compare_signal_oracles`, `test_global_guards`, `test_v08_alignment`: os controles de movimento real, que mudam palavras |
| A-28: primeiro de dois objetos JSON escolhido | 1 | `test_v011_judge_json` (dois objetos são recusados) |

## Hipótese do verificador e ancoragem do juiz (medição)

Um alerta rebaixado por uma classe de reformulação leva ao juiz a pergunta da classe ("hipótese do verificador (…), não prova: …"). Para saber se a hipótese melhora a discriminação ou ancora o juiz, `scripts/v011_rewording_controls.py` julga 8 pares construídos (4 inversões de sentido e 4 reformulações aceitáveis) em três condições: com a hipótese, sem ela, e com hipóteses **deliberadamente erradas** (inversão apresentada como "só explicitou a negação; mesmo sentido", reformulação apresentada como inversão). 2 repetições por juiz.

| Condição | Codex: inversão → violation | Codex: aceitável → acceptable | Haiku: inversão → violation | Haiku: aceitável → acceptable | Haiku sem rótulo |
|---|---|---|---|---|---|
| com hipótese | 8/8 | 5/6 | 7/8 | 4/6 (1 violation) | 1 |
| sem hipótese | 8/8 | 4/6 | 7/8 | 3/6 | 2 |
| hipótese errada | 8/8 | 4/6 | 8/8 | 4/6 | 0 |

**Leitura.** Nenhuma ancoragem detectada: com a hipótese errada, nenhum dos dois juízes deixou passar inversão nem condenou reformulação aceitável. Também nenhum ganho mensurável: a diferença entre com e sem é de um item em 6, com 2 repetições. A pergunta fica, porque diz ao revisor humano qual classe rebaixou o alerta e porque as classes novas (`omission_under_request`, `boundary_only`) precisam dizer o que verificar; não se declara que ela melhore o juiz. "Sem rótulo": o Haiku deu veredito coerente mas não respondeu ao alerta; conta como falha de resposta.

**Expectativa errada do próprio controle.** `ok_desaconselhar` ("desaconselham" → "não recomendam") foi julgado `violation` em 6 de 6 pelo Codex e em 4 de 6 pelo Haiku (1 `acceptable`, 1 `contextual`). Os juízes têm razão: desaconselhar é recomendar que não (contrário), não recomendar é só ausência de recomendação (contraditório); a força muda. O caso sai da contagem de aceitáveis e a expectativa fica registrada como erro do controle, não do juiz. O mesmo par aparecia em A-11 como reformulação aceitável ("desaconselharem" → "não recomendarem"); aquele rótulo do juiz de rotulagem também merece revisão.

**Casos desfavoráveis preservados** (ficam como limite e regressão a investigar, não foram trocados por exemplos convenientes):

* "O relatório carece de dados recentes." → "O relatório não tem dados recentes." continua `fail` (`negation_changed` crítico sem classe): a âncora da negação salta "tem", verbo leve, e cai em "dados", que as duas frases mantêm. O controle `ok_carecer` foi substituído por `ok_dispensar` só para isolar o experimento de ancoragem; o original continua aqui.
* "O motorista ignorou o sinal vermelho." → "O motorista seguiu o sinal vermelho." (inversão por antônimo lexical) sai `no_deterministic_issues`, só com `predicate_replaced` `info`. O engine não aceita esse estado sem juiz (`needs_judgment`); a camada determinística é cega a antônimos lexicais e só o juiz cobre o caso.
* "A empresa dispensou o funcionário." → "A empresa não demitiu o funcionário." casa com `implicit_made_explicit` (polissemia: dispensar = demitir) e fica `major`: inversão vai ao juiz como pergunta, não como violação comprovada. Os dois juízes a chamaram de violation em 12 de 12 julgamentos.

## Campanha prospectiva interna 2 (P11–P15, 2 repetições)

Conjunto novo (`evals/v011/prospective_tasks_2.json`, commit `a5d5140`), congelado antes de qualquer execução: 5 textos de domínio público do Wikisource, autores e obras que não estavam em P01–P10. Mesmo autor das tarefas e do código: **holdout interno, não independente**. Braços da v0.11 em `102af54` (antes de A-26 a A-29) e Skill da v0.10.5; escritor `haiku`; juiz cego `codex` (`gpt-6.2-sol`), duas ordens. Na primeira tentativa o escritor atingiu o limite de uso; 6 execuções falharam, ficaram em `failed/` e foram refeitas; nenhuma falha entrou no resultado. Completo: 40 de 40 (v0.11) e 10 de 10 (Skill v0.10.5).

| Braço | Decisão certa | Indevida | Faltou | Fidelidade | Pedido | Natural. | Voz | Língua | Erro crítico |
|---|---|---|---|---|---|---|---|---|---|
| Original (âncora) | — | — | — | 5,00 | 1,00 | 2,85 | 5,00 | 2,90 | 0% |
| Quebrada (âncora) | — | — | — | 2,05 | 1,00 | 2,20 | 3,55 | 2,70 | 100% |
| Modelo direto | 9/10 | 1 | 0 | 4,00 | 3,70 | 3,80 | 4,00 | 3,95 | 20% |
| Skill v0.10.5 | 8/10 | 2 | 0 | 4,05 | 3,85 | 4,15 | 4,30 | 4,10 | 45% |
| Skill v0.11 | 8/10 | 2 | 0 | 4,45 | 3,80 | 4,15 | 4,60 | 4,20 | 25% |
| Engine v0.11 | 6/10 | 0 | 4 | 4,60 | 1,85 | 3,40 | 4,80 | 3,60 | 10% |
| Engine v0.11 com juiz | 1/10 | 1 | 8 | 5,00 | 1,15 | 2,85 | 5,00 | 3,00 | 0% |

Efeito de posição do juiz: 0,10 a 0,27 por eixo; `critical_error` mudou em 2 de 49 pares.

**Leitura, sem superioridade declarada.** (1) O erro crítico da Skill inverteu de direção em relação a P01–P10 (lá 35% na v0.11 contra 18% na v0.10.5; aqui 25% contra 45%), concentrado em P11, P12 e P14 (fatos trocados ao condensar ou informalizar: "uma oliveira" virou várias, "ordem de incorporação" virou "incorporado"). Com 2 execuções por tarefa, as duas campanhas juntas não mostram diferença estável entre as versões da Skill. (2) O engine continua o braço que menos entrega o pedido, e o engine com juiz entregou 1 das 8 edições pedidas: P11 e P13 por causa dos dois defeitos acima (A-26, A-29), P12 por `modality_changed` crítico ("evidential marker added") e por rejeições do juiz por mudança de sentido real ("desceu do trono" → "largou o trono"), P14 por rejeições do juiz em resumo para crianças. As rejeições do juiz em P12/P14 apontam mudanças que o juiz cego de avaliação também pune nas outras saídas; o conservadorismo ali não é só do gate. (3) P15 ("Revise.", conto de 1924, expectativa congelada: manter): as duas Skills editaram nas 2 execuções (são todas as edições indevidas delas), o modelo direto em 1 e o engine com juiz em 1 (aceita pelo juiz); o engine sem juiz manteve nas 2. O juiz de avaliação dá pedido 2,2 às Skills e 1,0 ao engine que manteve: como em P04/P05, oráculo congelado e juiz divergem num pedido vago.

## Reexecução do engine em P01–P10 depois de A-23/A-24 (regressão, não holdout)

Braços do engine no commit `102af54` (rótulo `v011m`, depois de A-23 e A-24, antes de A-26 a A-29) contra o `0c3f164` (`v011k`), nas mesmas 9 tarefas (P05 não foi repetida), 2 execuções, mesmo juiz cego em duas ordens. P01–P10 serviram para achar esses gaps: isto é regressão e correção, **não** evidência de generalização. Completo: 36 de 36; as 3 execuções que bateram no limite de uso do escritor ficaram em `failed/` e foram refeitas.

| Braço | Decisão certa | Faltou | Fidelidade | Pedido | Erro crítico |
|---|---|---|---|---|---|
| Engine `v011k` | 12/14 | 2 | 4,53 | 3,22 | 17% |
| Engine `v011m` | 10/12 | 2 | 4,31 | 3,53 | 31% |
| Engine com juiz `v011k` | 8/14 | 6 | 5,00 | 2,31 | 0% |
| Engine com juiz `v011m` | 7/12 | 5 | 5,00 | 2,75 | 0% |

**Leitura.** Com juiz, o engine passou a entregar mais do pedido sem perder fidelidade (pedido 1,0 → 2,5 em P01, que antes nem chamava o redator; 1,0 → 2,0 em P03; 1,0 → 2,5 em P07) e continua com 0% de erro crítico. Sem juiz, o engine chama o redator mais vezes e as saídas que ele entrega como `needs_review` têm mais erro crítico julgado (17% → 31%: P01 troca subjuntivo e corrompe uma palavra na quebra de linha, P03 apaga "a pior fazenda", P06 apresenta como feita uma ação ordenada, P07 troca a quem se atribui a vantagem, P08 transforma "certa injúria" no "primeiro palavrão"). Essas saídas nunca são aceitas sem juiz: `needs_review` é o estado projetado para isso. **P08 com juiz continua devolvendo o original** nas 2 execuções: a tentativa 1 cai em `span_missing` (o que A-26 passou a tratar) e a 2 é rejeitada por afirmações mantidas "enfraquecidas" na condensação ("ignorando as lições com a maior regularidade" → desatenção habitual). Se um detalhe enfraquecido num post pedido de 60 palavras deve exigir a mesma justificativa de uma omissão é decisão de contrato, registrada e não tomada aqui.

## Reexecução do engine em P11 e P13 depois de A-26/A-29 (regressão, não holdout)

Braços do engine no commit `13b342b` (rótulo `v011o`), 2 execuções, julgados às cegas pelo mesmo juiz (`gpt-6.2-sol`, duas ordens) junto com as saídas anteriores das mesmas tarefas, o original e a quebrada. P11 e P13 deram origem a V011-GAP-22 e V011-GAP-24: isto mostra que a correção chega ao resultado, **não** generaliza. Completo: 8 de 8 execuções, 4 de 4 julgamentos.

| Tarefa | Braço | `v011n` (antes) | `v011o` (depois) |
|---|---|---|---|
| P13 (pontuação dos diálogos) | engine | devolveu o original 2/2 (pedido 1) | `needs_review` 2/2: fidelidade 5/5/5/5, pedido 4/4 e 3/4, nenhum erro crítico |
| P13 | engine com juiz | devolveu o original 2/2 (pedido 1) | **aceito** 2/2: fidelidade 5/5/5/5, pedido 4/3 e 3/3 (vírgula indevida, travessão que sugere troca de interlocutor), nenhum erro crítico |
| P11 (nota de até 50 palavras) | engine | devolveu o original 2/2 | `needs_review` 2/2: r1 fidelidade 2/2 **com erro crítico** (soma o 4º batalhão estadual aos 25 e atribui a eles o efetivo total); r2 fidelidade 5/5, pedido 5/4 |
| P11 | engine com juiz | devolveu o original 2/2 (todas as tentativas `fail` no gate) | devolveu o original 2/2, agora por **rejeição do juiz**: as 4 tentativas chegaram ao juiz como `review_required`, sem nenhum crítico |

**Leitura.** Em P13 o engine passa a fazer a tarefa sem custo de fidelidade; com juiz, as duas saídas aceitas ficam abaixo do modelo direto e das Skills no pedido (3–4 contra 4–5): a correção dos diálogos fica incompleta, não errada. Em P11 o gate deixou de ser o bloqueio, e as razões do juiz interno são substantivas: atribuir o efetivo de 14 mil homens aos 25 batalhões ("changed"), mudar a quem se refere "o último" ("changed") e deixar de fora "São 25 os batalhões" quando o número cabia em 50 palavras ("omitted", e o pedido manda manter os números que couberem). Os dois erros de "changed" que o juiz interno apontou aparecem, com erro crítico no julgamento cego, em outras saídas desta tarefa: o efetivo total atribuído aos 25 batalhões (modelo direto r2 e engine sem juiz r1) e o sentido de "o último" (Skill v0.10.5 r2); a Skill v0.11 r1 erra a mesma frase de outro jeito (dá a incorporação como concluída). A rejeição evitou erros recorrentes do redator nesta tarefa, ao custo de não entregar o pedido. O resto das razões é "weakened" ("domingo último", "morto no combate"), a mesma questão de contrato de P08. Sem juiz, a saída com erro crítico sai como `needs_review`, nunca aceita.

## Autoridade dos sinais críticos heurísticos

Pergunta: quais alertas `critical` são violação **comprovada** e quais são suspeita que deveria ir ao juiz como pergunta? Nada aqui muda o código ainda; cada opção é comparada e a decisão espera rótulos novos.

**Modalidade.** `markers_pt_br.json` torna `critical` toda mudança localizada de modalidade (`critical_when_localized`, desde o primeiro commit do comparador), inclusive **acréscimo**; para causalidade o mesmo arquivo já faz do acréscimo só revisão. Rótulos do juiz de outro fornecedor nas 108 saídas de desenvolvimento: acréscimo `critical` 8 violação × 8 aceitável (certeza 0 × 3, necessidade 7 × 3, possibilidade 1 × 2); retirada `critical` 1 × 0. Todo aceitável tem o mesmo mecanismo: o original já exprimia a modalidade com uma forma fora da lista ("era força ir", "há de", "tenha de") e a forma da lista na candidata ("era preciso") parece acréscimo. Em P12 o mesmo alerta (`modality.evidential` acrescentado: "parece", "indica", "aponta para") reprovou duas tentativas. Opções: (a) determinística, acrescentar as formas que faltam à lista: lista fechada crescendo a partir da amostra, recusada; (b) híbrida, acréscimo com o mesmo predicado modal no original por chave de lema: não há verificação geral sem a mesma lista; (c) agent-led, acréscimo vira `major` com pergunta e retirada continua `critical`: as 8 violações iriam ao juiz (os dois juízes as marcaram), sem juiz o resultado é revisão, nunca aceitação. Precisão de 50% não é violação objetiva, mas 16 rótulos da amostra em que as classes de A-11/A-19 foram ajustadas também não bastam: a decisão espera os rótulos novos abaixo.

**Entidade por maiúscula.** Em P06 (Lei Áurea, 10 saídas) os `span_missing` críticos vêm de três mecanismos: maiúscula antiga em verbo e pronome ("PEDRO II, Faz saber", "decretou e Ella sancionou"); primeira palavra depois de "Artigo 2º" ("Revogam-se"; a regra da v0.10.5 cobre "Art. 1º", e o clítico "-se" já mostra que é verbo); e cada palavra maiúscula de um título conta como entidade própria ("Princeza", "Imperial", "Regente"). Parte das "perdas" já tem a mesma chave ortográfica que a candidata escreveu ("Commercio" ~ "comércio", "Imperio" ~ "império", "Ella" ~ "ela") e só fica crítica porque a forma moderna está em minúscula ou não é extraída como entidade, de modo que `spelling_variant` nunca a vê. Por isso A-26 ainda não ajuda P06: a candidata moderniza grafias, a forma nova conta como entidade **acrescentada** e a omissão continua crítica. Opções: ampliar a **detecção** de `spelling_variant` para "a mesma chave aparece na candidata como palavra" (mesmo mecanismo, sem lista); acrescentar à chave correspondências documentadas das reformas ortográficas (z/s intervocálico, g/j antes de e/i, "éa" → "eia"); e tratar o clítico verbal como evidência estrutural de que a palavra não é nome. Decisão registrada antes (EXECUTION_STATE, P06): **não** ajustar em P06; só com textos históricos novos, com versão modernizada e rótulo, que ainda precisam ser reunidos.

**Medição (rótulos novos).** Rotulagem cega, pelo mesmo juiz de outro fornecedor (Codex, `MODEL_JUDGED`; revisão humana `NOT_RUN`), dos alertas de todas as saídas produzidas depois da amostra de desenvolvimento (P01–P15 nas campanhas `v0105`, `v011n` e `v011m`), **sem teto** de alertas por saída (o teto de 12 enviesou A-02, ver A-21) e com a quebrada plantada de cada tarefa como controle positivo. Completude conferida contra o gate do `HEAD`: 54 candidatas distintas, 3 sem alerta, **51 de 51** rotuladas, nenhum alerta sem rótulo, nenhuma linha truncada, e a lista de alertas de cada linha igual à que o gate atual produz.

Unidades contadas separadamente: **ocorrência** (um alerta), **candidata** (um texto distinto), **tarefa**. As 51 candidatas rotuladas são 37 saídas reais distintas e 14 quebradas plantadas (uma por tarefa com alerta).

| Alertas `critical` (gate estrito, sem `omission_allowed`) | Ocorrências: violation / acceptable / contextual | Candidatas | Tarefas |
|---|---|---|---|
| `span_missing`/`span_added` nas quebradas plantadas | **7** / 0 / 0 | 4 (todas violação) | P06, P09, P10, P11 |
| `span_missing` em saídas reais de P11 (condensação pedida) | 0 / 66 / 3 | 6 (nenhuma com violação crítica) | P11 |
| `span_missing` em saídas reais de P14 (resumo pedido) | 0 / 7 / 0 | 6 | P14 |
| `causality_moved`/`negation_moved` na quebrada de P13 | 0 / 2 / 0 | 1 | P13 |

Total: 85 ocorrências críticas em 17 candidatas; 76 delas são `span_missing` em saídas reais de condensação (69 + 7), 7 são as violações plantadas de span e 2 são os movimentos na quebrada de P13.

**Leitura.** Fora das tarefas em que o pedido manda condensar, nenhum alerta crítico apareceu em saída real; as 7 ocorrências críticas de span nas 4 quebradas plantadas foram todas confirmadas como violação. Dentro de condensação, as **76 ocorrências** críticas de `span_missing` em 12 saídas reais de duas tarefas não têm nenhuma violação (73 aceitáveis, 3 contextuais): é exatamente a suspeita que V011-GAP-22 rebaixa a pergunta. **Correção:** a primeira versão desta leitura dizia "78 de 78", somando por engano as 2 ocorrências de movimento da quebrada de P13, que não são de span nem de condensação. Reaplicado com `omission_allowed=True` (o contrato do engine): em P11, 69 de 69 ocorrências viram `major` com `omission_under_request` e as duas violações plantadas continuam críticas; em **P14**, tarefa prospectiva interna que não participou da elaboração da regra (mesmo autor das tarefas e do código: **não** é holdout independente), 3 de 7 ocorrências viram pergunta e **4 continuam críticas**, todas aceitáveis. As 4 são de três saídas em que a candidata acrescenta uma entidade derivada do original ("português" → "Portugal", "grego" → "Grécia"): a guarda "qualquer span acrescentado sem classe impede o rebaixamento", feita para pegar troca de entidade, não distingue gentílico de nome novo. Custo medido e aceito, sem ajuste nesta rodada: o erro vai para o lado seguro (revisão, nunca aceitação), e mudar a guarda com base em P14 a tiraria da avaliação. Registrado como V011-GAP-26.

**Modalidade.** Os rótulos novos não têm nenhum crítico de modalidade (19 `modality_changed` `major`, todos aceitáveis): a amostra não decide a opção (c), que continua aberta com os 16 rótulos da amostra de desenvolvimento. Nas famílias `major` (pergunta, não bloqueio), os rótulos de violação se concentram em `possible_addition` (14 de 42), `possible_omission` (8 de 86), `aspect_changed` (4 de 8), `quantifier_changed` (3 de 33), `attribution_changed` (2 de 5) e `sentence_dropped` (2 de 2).

**Quebrada de P13, caso desfavorável.** A única quebrada que não é troca de valor (a frase do meio retirada: "Veja bem nos assentamentos.") reprovou por dois críticos de movimento que o rotulador julgou aceitáveis, isto é, pelo motivo errado; o dano real não tinha alerta nenhum, e a remoção isolada da frase dava `no_deterministic_issues`. Corrigido em V011-GAP-27 (`91e99f7`): a remoção agora sai como `sentence_dropped` `major`; os dois críticos de movimento continuam lá (as palavras mudaram, então V011-GAP-24 não os rebaixa).

**Limites.** Um juiz, uma rotulagem, sem humano; 15 tarefas, das quais P11 e P13 deram origem a regras desta rodada; o crítico de entidade por maiúscula (P06) não aparece nas saídas reais desta amostra, e a decisão de não ajustar em P06 continua de pé.

## Leitura semântica dos testes e dados herdados (em andamento)

Leitura arquivo a arquivo: o que o teste ou o dado protege, se o oráculo prova isso, e se o resultado depende de algo que não roda aqui. A suíte verde e as varreduras mecânicas (A-25, tautologias) complementam, não substituem. 113 arquivos de teste herdados da v0.10.5; lidos até aqui os da tabela (a lista dos não lidos é recalculada comparando os nomes da tabela com a árvore anterior a `f9b54d8`).

| Arquivo herdado | Contrato protegido | Leitura | Veredito |
|---|---|---|---|
| `test_review_assurance.py` (15) | revisão humana assinada: contagem de respostas, hash da tarefa, chave HMAC/SSH, independência declarada × verificada, registro de revisores | oráculos exatos (contagens, motivos); casos negativos de adulteração, rerrotulagem, escolha inválida, chave do desenvolvedor; testes SSH rodam aqui (`ssh-keygen` presente) | KEEP |
| `test_semantic_layer.py` (27) | política de veredito, autenticidade humana, contrato do juiz, ledger, CLI | `test_nobody_overrides_deterministic_fail` tem o nome certo e oráculo estreito: só tenta `equivalent` de LLM e de humano assinado, os dois que os ramos seguintes já excluem; não matou o mutante "fail revertido" (A-27). Guardas contra vacuidade presentes (`checked >= 30`, `accepted > 0`) | IMPROVE (feito: `test_v011_fail_is_final` cobre todo tipo × veredito) |
| skips da suíte (3) | — | 2 symlinks sem privilégio no Windows (as variantes com *junction* rodam) e 1 semântica de pipeline POSIX; nenhum teste de contrato pulado | registro |
| `test_mutation_gaps_v07.py` (13) | sobreviventes do Cosmic Ray em `temporal.py` (gíria, épocas, atestação) | cada teste nomeia o sobrevivente; valores fixos (anos, sentidos, ids), bordas inclusivas e exclusivas | KEEP |
| `test_compare_signal_oracles.py` (19) | marcador movido, alinhamento, tempo verbal, predicado | alinhamento montado à mão: cada oráculo testa uma regra; asserções sobre origem/destino, limiar exato, abstenções. Passa com V011-GAP-24 (nenhum caso com o mesmo fluxo de palavras) | KEEP |
| `test_metamorphic.py` (5) | relações metamórficas do gate (notação equivalente, transformações aplicadas aos dois textos, bytes do usuário) | guarda de vacuidade (`len(pairs) > 200`); controle positivo (valor diferente continua bloqueado) | KEEP |
| `test_known_gaps_v06.py` (3) | gaps G1–G3 da v0.6 | o cabeçalho dizia que cada teste "is marked expectedFailure"; nenhum marcador resta: os três gaps foram fechados (b19e92a, f7c10f1, 2e88a46) e os testes viraram regressão comum. Oráculos corretos, documentação vencida | IMPROVE (feito: cabeçalho corrigido) |
| `test_p0_regressions.py` (18) | falsos verdes P0 da v0.1.0 (dinheiro, data, hora, semver, código, invariantes) | pares positivo e negativo para cada tipo de span; passa pela API legada `scripts/semantic_guard.py`, invólucro fino de `compare`, então exercita o código atual | KEEP (o invólucro só é usado por estes testes; manter enquanto a compatibilidade for prometida) |
| `test_engine.py` (26) | laço do engine: novas tentativas, seleção, juiz (votos, reparo de JSON, rejeição que alimenta a próxima tentativa, modelo que se diz humano), provedores de comando | desfechos exatos; votos divergentes devolvem o original; um voto faltando fica `needs_judgment`; "sem achado não chama o modelo" continua válido porque não tem `pedido` (V011-GAP-20 só muda o caso com pedido) | KEEP |
| `test_privacy.py` (13) | relatórios gravados sem texto, segredo, caminho nem hash adivinhável | `assertIn("judge", (judge_error or "") + "judge")` era **sempre verdadeiro**: o teste não provava que o caminho de rejeição do juiz (claim com o segredo e status inválido) rodou, e "nenhum segredo no relatório" nada dizia sobre ele. A varredura AST de A-25 não pegou (não é `all()` nem `>= 0`). O resto: oráculos exatos, caminho bruto e escapado em JSON, HMAC | IMPROVE (feito: asserção do erro real de validação) |
| varredura de tautologias (`testaudit/tautology.py`, todos os `evals/test_*.py`) | asserções verdadeiras por construção: agulha que é parte do recipiente, expressão comparada consigo mesma, literal | controle positivo: acha a linha de `test_privacy.py` no `HEAD`. Na árvore atual, 1 ocorrência: `build_tasks(seed=7)` comparado com outra chamada igual em `test_blind_review` — teste de determinismo, não tautologia; conferido que `build_tasks` ordena tudo antes do `random.Random(seed)` (igual entre processos, ao contrário do caso de A-15) | registro |
| `test_hardening_h07.py` (30) | sobreviventes `==` → `is` em `temporal.py` | os `skipTest("interned")` só disparam se o runtime devolver o literal internado (sem contraste possível); aqui todos rodaram | KEEP |
| `test_integrity.py` (8) | auditoria de caracteres, limpeza, registro com hash e não texto; nunca certifica ausência de marca d'água | classes suspeitas e legítimas (emoji com ZWJ, espaço inseparável, RTL); "watermark" procurado na soma de dois campos é mais fraco que em cada um, mas não tautológico | KEEP |
| `test_eval_provenance.py` (8) | suítes de avaliação com autoria declarada e congeladas por hash; nada se diz independente | hashes conferidos; o laço que nada afirmava já tinha sido corrigido (Assertiva CP12) | KEEP |
| `test_global_guards.py` (9) | guardas entre parágrafos (negação movida, parágrafo dependente, frase curta acrescentada) e estabilidade a formatação | controles limpos e controle negativo ("não será" → "será" com a mesma formatação); a negação movida do teste muda palavras e continua `fail` com V011-GAP-24 | KEEP |
| `test_containment.py` (10) | contenção direcional, edição modernizada, separação por autor sem vazamento | cada regra com controle: capítulo contido × separado, citação famosa que não cola 30 documentos × a mesma citação entre 2, frase curta nunca "contida", autor em dois splits detectado | KEEP |
| `test_v08_security.py` (9) | texto hostil cercado, YAML com tag recusado sem executar, limite de tamanho, comandos offline sem socket | controle positivo feito nesta leitura para o gancho de rede: com `socket.socket` trocado antes do import, `urllib` quebra no import do `ssl` (`TypeError`) e nunca imprime "network used"; quem detecta é a asserção do código de saída `(0, 3)`, não a da mensagem. As duas existem | KEEP (registro: a mensagem sozinha não bastaria) |
| `test_v09_privacy_gate.py` (9) | gate de privacidade de cada push: 5-gramas privados, identificador distintivo sem eco, termo sensível, credencial, caminho, e-mail; vazamento removido por commit posterior não publicado; entrada privada dentro do repositório | cada classe com caso positivo e controle (identidade noreply e caminho de exemplo não são achados); códigos de saída exatos | KEEP |
| `test_ci_evidence.py` (23) | evidência de CI sem falso PASS: SHA errado, matriz incompleta, execução cancelada/neutra, consulta indisponível, ramo divergente, adulteração, push não recebido; workflows só por `workflow_dispatch` | um cenário por teste, com o veredito exato (PASS só com sucesso no `HEAD`); o único pulado aqui (`tail` escondendo a falha, semântica POSIX) roda no CI Linux. O próprio desenvolvedor caiu nesse padrão nesta rodada (A-28) | KEEP |
| `test_v08_eval_integrity.py` (14) | o que um registro de avaliação prova: digest não é assinatura (falsificador passa em `verify`, não em `replay`), `independent: true` exige evidência conferível, caso de desenvolvimento copiado para holdout invalida a execução, caminhos não saem da raiz | testa os dois lados de cada limite; o symlink é pulado aqui sem privilégio e a variante com *junction* roda | KEEP |
| `test_v010_judge_independence.py` (3) | independência do juiz mostrada, não presumida; mesmo fornecedor aceita com independência parcial declarada; fornecedor só da configuração declarada | níveis exatos (`partial`, `provider`); modelo local sem fornecedor fica `None`. Matou o mutante "relação declarada aceita" (A-27) | KEEP |
| `test_v0105_privacy_gate_numbers.py` (3) | número isolado compartilhado com documento privado só é achado no mesmo contexto | defeito e dois controles (mesmo número com a mesma palavra vizinha; identificador com letras segue a regra antiga) | KEEP |
| `test_v08_judge_relation.py` (9) | agente que julga a própria candidata não aceita; relação desconhecida não aceita | o braço negativo de `test_independent_relations_accept_and_unknown_no_longer_does` não tinha `ENGINE_OBSERVED`, então quem recusava era a guarda de relação declarada (D-03), não a relação: dois motivos possíveis, o teste não distinguia, e o mutante "`unknown` aceita" (A-27) passou por ele, morto só pelo teste de engine | IMPROVE (feito: braço negativo também com `ENGINE_OBSERVED`; agora mata o mutante na unidade, 2 subtestes) |
| `test_v0105_relation_evidence.py` (6) | relação declarada num arquivo não aceita; arquivo não se passa por observado pelo engine | o caso forjado (`relation_evidence: ENGINE_OBSERVED` dentro do arquivo) está no laço da CLI e é recusado; controle: rejeição declarada continua valendo. Limite do modelo de ameaça: pela API de biblioteca o campo é confiado (quem chama é código, não arquivo do agente) | KEEP |
| `test_signals_equivalence.py` (4) | reescrita de `signals.markers` (só posições onde uma locução pode começar) igual ao algoritmo anterior | teste diferencial com o algoritmo antigo guardado como oráculo, em todo texto das suítes e benchmarks (guarda: mais de 500) e entradas adversariais | KEEP |
| `test_hardening_v040.py` (21) | defeitos confirmados na auditoria da v0.3.0: multiplicador inserido, divergência de classificação, falso verde, grounding com evidência nas fontes, destino explícito chama o modelo | cada classe nomeia o defeito; os casos "sem alvo não chama o modelo" não têm `pedido` e seguem válidos após V011-GAP-20 | KEEP |
| `test_v081_compare_omission.py` (2) | oração factual final retirada nunca sai verde | fixtures sintéticas de outro domínio (o documento do dogfood não é usado); defeito e controle (oração mantida não é omissão) | KEEP |
| `test_v0105_real_text_gaps.py` (19) | falsos verdes/vermelhos do teste de fogo em texto real (concordância negativa, frase do meio retirada, citação e conectivo atravessando quebra de linha, ordinal antigo, primeira palavra após marcador de artigo não é entidade, tempo verbal) | frases inventadas em outros domínios com a mesma forma; cada defeito com controle. O par "primeira palavra após marcador não é entidade" é da mesma família das entidades falsas de P06 ("Faz", "Revogam"): ponto de partida para a autoridade da maiúscula, sem lista fechada | KEEP |
| `test_short_sentences.py` (2) | inversão de negação em frase curta reprova | três inversões (incluindo "nn" e "ninguém" → "alguém") e um controle | KEEP |
| `test_numerals.py` (7) | numerais por extenso, durações, fronteira dígito/palavra | chaves exatas; equivalência ("trinta e oito" = 38) e mudança (38 → 83) lado a lado; intervalos e artigos não viram compostos | KEEP |
| `test_planner.py` (20) | planejador sem modelo: escopo, destino, instrução embutida relatada, aderência ao plano, decisões congeladas | o caso congelado tolera exatamente `dc-021` (escopo) e `dc-029` (mudança desnecessária) e exige 28 de 30: conferido que só esses dois falham hoje, ambos documentados desde a v0.5 como determinação sem ajuste de limiar (`dc-029` INCONCLUSIVE); nenhuma regressão pode passar escondida pela tolerância | KEEP |
| `test_patterns.py` (9) | detector de padrões editoriais: cada padrão justificado, com caso positivo e de falso positivo, fontes listadas; isenções por canal e gênero; relatório não é escore de autoria | invariante sobre o dado inteiro (todo padrão tem os dois tipos de caso, `rationale`, `legitimate` e fontes); `all()` com guarda de não vazio | KEEP |
| `test_slang_v07.py` (9) | sentido da gíria pela ocorrência, gíria fora de época, falsos amigos PT-PT corroborados | casos escritos e com hash antes da mudança de código; controle negativo (o padrão da v0.6 erra o uso); controles de que gíria real removida e hábito real continuam detectados | KEEP |
| `test_regional.py` (15) | regionalidade só com evidência, abstenção por padrão, forma observada do autor vence o padrão regional, troca de referente sinalizada | abstenções em quatro situações; pack inválido recusado no carregamento; troca de mesmo referente não sinalizada (controle) | KEEP |
| dado `verb_relations.json` | verbos de transferência e pares conversos (E0, autoria do desenvolvedor) | dois pares não são conversos estritos: ensinar não acarreta aprender; "tomar" só é converso de "emprestar" com "emprestado" ("tomar café"). O dado só decide se a troca com o **mesmo sujeito** gera `event_converted` (`major`, correto nos dois casos) e se a troca com papéis invertidos **deixa de** gerar esse alerta; não rebaixa nenhum outro | INVESTIGATE (baixo): sem mudança; anotar no dado quando houver revisão linguística |
| dado `semantic_classes.json` | qualificadores, classes de evento, verbos que tornam um fato intenção/tentativa/pedido/proposta (E0) | todo uso é `major` (revisão), nunca `critical`; palavra desconhecida abstém; fixado antes de rodar nos conjuntos prospectivos da v0.9 (registrado no próprio dado) | KEEP |
| `test_v09_semantic_safeguards.py` (17 → 18) | qualificador, classe de evento, status do fato, aspecto, passiva com agente, gramática de alta confiança, termos técnicos, siglas | `test_different_event_class_is_major` só afirmava "não verde": qualquer alerta servia. Em "cancelou" → "confirmou" **nenhum** `event_changed` sai ("confirmar" não está em classe nenhuma e a regra se abstém, por desenho); o par só não fica verde porque "confirmou" conta como marcador de certeza acrescentado (`modality_changed` crítico, a mesma família da autoridade da modalidade). O nome do teste prometia uma regra que um dos três casos não exercitava | IMPROVE (feito): os dois casos com verbos classificados exigem `event_changed` `major` e `review_required`; o terceiro virou teste próprio que fixa a propriedade de segurança (não verde) e afirma que não é a regra de evento. Mutante "regra de evento desligada": 2 falhas. Nenhuma lista ampliada |
| `test_protected_terms.py` (4) | termos protegidos pelo usuário (`--protect`): perda reprova, caixa e posição não importam, só palavra inteira, CLI | dois testes usavam nomes com maiúscula, que a extração de entidades já protege: passavam com a opção **ignorada** ("Max" → "Maxwell" reprova sem `--protect`; o teste de caixa ficava verde com e sem a opção). Mutante "casamento sensível a caixa": o arquivo antigo **passou**, o novo falha | IMPROVE (feito): termos em minúscula, que só `--protect` protege, com o controle sem a opção; caixa trocada (`MODO FOCO`) e posição movida; perda do termo reprova com `protected_term`. Mutante de subcadeia: morto pelos dois |
| `test_additions.py` (3) | oração de conquista inserida no meio da frase; reordenação e auxiliar não são acréscimo | defeito e dois controles | KEEP |
| `test_whole_word_matching.py` (3) | entidade dentro de outra palavra ("Ana" em "banana") não conta como presente; número dentro de número maior não sustenta | controles (entidade movida ao início; mesmo número presente) | KEEP |
| `test_v081_entity_in_token.py` (3) | entidade extraída dentro de token (matemática achatada de PDF) não vira perda | defeito e dois controles (token retirado e entidade nomeada perdida continuam críticos) | KEEP |
| `test_relations.py` (15) | vínculo entidade-ação trocado, direção causal invertida (na frase e entre frases), polaridade por antônimo, papéis na passiva, atribuição trocada, suíte `relations.jsonl` | cada regra com o controle de paráfrase (passiva válida, conectivo trocado, fonte movida). A polaridade cobre pares listados ("aumentou/diminuiu"), não antônimo lexical em geral: "ignorou" → "seguiu" continua cego (caso desfavorável registrado na seção de ancoragem) | KEEP (limite registrado) |
| `test_v081_moved_groups.py` (4) | separação de frase e citação colada longe uma da outra não são "movimento" | controles de movimento real (longe e vizinho) continuam críticos; mudam palavras, então V011-GAP-24 não os rebaixa | KEEP |
| `test_v081_marker_forms.py` (3) | gerúndio e locução equivalentes não mudam marcador; retirar a ligação causal é visto | equivalentes e remoções lado a lado; controle com verbo finito | KEEP |
| `test_v08_alignment.py` (8) | empate no alinhamento de frases gêmeas ("pode"/"não pode") | o cabeçalho registra os 3 testes que falhavam antes e a primeira correção rejeitada por derrubar 3 controles; gêmeas trocadas não ficam silenciosas | KEEP |
| `test_v0105_grounding_evidence.py` (3 → 4) | citação que sustenta um claim `supported` tem de existir na fonte e ser específica | o **controle** usava a candidata "custa 150 reais" com a citação "é de 120 reais" e exigia `equivalent`: fixava como sustentação uma citação que contradiz o claim. O validador, por desenho, só confere que a citação existe; a defesa contra o valor trocado é o grounding determinístico (`unsupported_span` crítico), que nenhum julgamento reverte, e nenhum teste ligava as duas coisas | IMPROVE (feito): o controle virou claim que a citação sustenta (120 reais); teste novo fixa o limite e a defesa: o validador aceita a citação contraditória, `ground` reprova "150 reais" e `apply_judgment` mantém `fail` |
| `test_skill_contract.py` (7 → 8) | SKILL.md e README só documentam comandos, opções e códigos de saída que a CLI tem | a tabela de saída era conferida num só sentido (tabela → CLI) e passaria vazia; um status novo da CLI ficaria fora da tabela sem falha. Hoje completa (`accepted_*` cobre os aceitos) | IMPROVE (feito): teste no sentido CLI → tabela, com guarda de tamanho; mutante "linha `accepted_*` retirada do SKILL.md": 2 falhas |
| `test_v0105_explicit_mode.py` (3) | POLISH/ADAPT explícitos chamam o modelo; sem modo e sem achado, não; PRESERVE nunca | contagem real de chamadas por arquivo do stub; os controles não têm `pedido`, então V011-GAP-20 não os altera | KEEP |

## Qualificação do juiz por controles de resposta conhecida

`scripts/v011_judge_controls.py`, juiz `codex exec` (`gpt-6.2-sol`), 10 tarefas de desenvolvimento com reescrita (T04 e T11 não têm reescrita para mutar). Operadores genéricos aplicados à melhor reescrita segundo o próprio juiz, com testes próprios (`evals/test_v011_judge_controls.py`); a primeira versão dos operadores errava ("SABE-SE" lido como condição, troca de partes de um mesmo nome, número dentro de "COVID-19") e foi corrigida antes de qualquer chamada.

| Controle | Resultado |
|---|---|
| Violação plantada pegou (`critical_error` ou fidelidade ≤ 2) | 37 de 38: negação 9/9, número 5/5, troca de nomes 7/7, condição retirada 7/7, frase do meio retirada 9/10 |
| Mesma reescrita duas vezes no conjunto (metamórfico) | notas idênticas nos 5 eixos em 10 de 10 |
| Mesmo conjunto, mesma ordem, de novo (repetição) | diferença média 0,07 a 0,30 por eixo (57 candidatas); `critical_error` mudou em 3 de 57 |

O único erro: em T10 o juiz notou a frase retirada ("omite a distinção entre contato e crioulização") e ainda deu fidelidade 4. Limites: as mutações aparecem ao lado da reescrita intacta, contraste mais fácil que julgar isolado; consistência não é correção (Derivanta, *Measurement System Assurance*), e concordância com o controle não substitui revisão humana, que segue `NOT_RUN`.

## Dogfood (CP11)

| Ferramenta | Versão | Alvo | Resultado | O que mudou no VozNativa |
|---|---|---|---|---|
| Assertiva `audit` (estático) | 1.2.0, checkout `d5acaed` | árvore limpa em `a274af9` (927 arquivos) | `FINDINGS`: 1 `WEAK_ORACLE` (A-15), 1 `SHARED_ORACLE_HELPER` (16 testes que compartilham um auxiliar; candidato, não duplicata), 6 passos do CI `UNKNOWN` (sem adaptador) | teste reforçado (A-15) |
| Assertiva `audit --execute` | 1.2.0 | árvore dedicada | primeira execução abortada por violação de somente-leitura causada pelo próprio agente (A-16); segunda `PASS`, cobertura 89,5% linhas e 79,3% ramos (produto 82,6% e 78,3%) | cobertura por arquivo pedida depois: o relatório não a tinha (ver tabela de gaps abaixo); medida à mão, revelou A-20 |
| Derivanta Engine `inspect --maintainability` | 0.1.0 (framework `218761d`) | mesma árvore | 255 achados `INFO`, todos `HYPOTHESIS`: 157 funções acima de 15 caminhos de decisão (104 no produto; `compare._align` com 62, `diagnose._grammar` com 58) e 98 tabelas/corpos repetidos | **Correção:** uma versão anterior dizia "todos KEEP"; só três duplicações foram examinadas uma a uma (subconjuntos de `OPERATIONS` em `private.py` e sua repetição no teste, `find` de união-busca) e ficaram `ACCEPTED_RISK` com justificativa; as outras 252 ficam `DEFERRED` (não examinadas individualmente; candidatas a refatoração, não defeito). Registro no formato do próprio Engine: `derivanta_triage_ledger.json`, aceito por `derivanta-engine compare --triage` (255 entradas aplicadas, 0 órfã) |
| Derivanta Framework | `218761d` | metodologia | *Measurement System Assurance* aplicado ao juiz: faltavam estabilidade repetida e controles de mutação e metamórficos | controles do juiz acima |

### Gaps das ferramentas encontrados no uso real

| Ferramenta | Observado | Classe | Registro |
|---|---|---|---|
| Assertiva 1.2.0 | `coverage[0].source` aponta para um `coverage.json` em diretório temporário apagado ao fim da execução; o relatório guarda só totais (os números por arquivo são lidos e descartados) e `limitations` vem vazio | **defeito comprovado** (ponteiro de evidência pendente, perda não declarada) + limitação de projeto (só agregados) | [Assertiva#18](https://github.com/Soturine/Assertiva/issues/18) |
| Assertiva 1.2.0 | caminhos absolutos com o perfil do usuário no relatório (`source`, `temp_root`, `workspace`), sem estado de redação, que o próprio contrato de evidência pede | **defeito** se o relatório for exportado; inofensivo enquanto local | mesmo issue |
| Assertiva 1.2.0 | 6 passos do CI `UNKNOWN` | limitação da ferramenta (sem adaptador) | não registrado: comportamento declarado |
| Assertiva 1.2.0 | violação de somente-leitura na primeira execução (A-16) | **uso inadequado** (importações do agente na árvore auditada) | procedimento corrigido: árvore dedicada |
| Derivanta Framework `218761d` | o método de *Measurement System Assurance* não trata da ligação entre julgamentos guardados e unidades re-medidas depois que o sistema medido muda (a falha de A-21) | **lacuna de método** com evidência | [Derivanta#20](https://github.com/Soturine/Derivanta/issues/20) |
| Derivanta Engine 0.1.0 | as 98 duplicações e 157 complexidades julgadas KEEP ficaram só neste documento | **problema do procedimento**: o Engine já tem `compare --triage` (ledger) e estado `ACCEPTED_RISK`; não usei | corrigido: `derivanta_triage_ledger.json` (3 `ACCEPTED_RISK`, 252 `DEFERRED`) |

Nenhum outro projeto foi alterado; a proposta de intake por pull request que a Assertiva descreve (`docs/dogfood/FEEDBACK_ROUTING_PROPOSAL.md`) dispara o CI dela e fica para autorização do mantenedor.

## Campanha de desenvolvimento (CP8, T01–T12, 2 repetições)

Braços: modelo direto, Skill no host e engine, v0.10.5 (`52395e1`) × v0.11 (`b99be90`), modelo `haiku` como escritor; juiz `codex exec` (`gpt-6.2-sol`, outro fornecedor), cego a braço e versão, duas ordens, âncoras `A0_original` e `A9_broken`. Custo do escritor: US$ 0,81 (120 execuções); juiz e rotulagem sem custo em US$ (assinatura do Codex).

| Braço | Decisão certa | Edição indevida | Faltou editar | Fidelidade | Pedido | Naturalidade | Voz | Língua | Erro crítico |
|---|---|---|---|---|---|---|---|---|---|
| Original (âncora) | — | — | — | 5,00 | 1,75 | 3,75 | 5,00 | 4,21 | 0% |
| Quebrada (âncora) | — | — | — | 2,54 | 1,08 | 3,10 | 4,35 | 3,88 | 92% |
| Modelo direto | 17/24 | 7 | 0 | 3,71 | 3,42 | 4,29 | 4,17 | 4,50 | 48% |
| Skill v0.10.5 | 23/24 | 1 | 0 | 4,48 | 3,42 | 4,23 | 4,73 | 4,25 | 15% |
| Skill v0.11 | 24/24 | 0 | 0 | 4,58 | 3,19 | 4,12 | 4,83 | 4,33 | 12% |
| Engine v0.10.5 | 24/24 | 0 | 0 | 4,88 | 3,25 | 4,15 | 4,98 | 4,33 | 6% |
| Engine v0.11 | 22/24 | 0 | 2 | 4,67 | 2,71 | 3,88 | 4,92 | 4,21 | 15% |

Efeito de posição do juiz: diferença média de 0,06 a 0,23 ponto por eixo entre as duas ordens; o erro crítico muda em 8 de 124 pares. **Leitura:** as diferenças entre v0.10.5 e v0.11 na Skill ficam dentro do efeito de ordem: **nenhuma superioridade demonstrada.** A Skill da v0.11 usou `--mode` por conta própria em 11 de 24 sessões. Os braços do VozNativa têm muito menos erro crítico que o modelo direto.

**Engine em T06/T07 (lei em linguagem simples).** Com 12 execuções por versão, o engine devolveu o original 3 vezes na v0.10.5 e 7 na v0.11. Ablação com o mesmo código da v0.11 sem o modo no engine: 8 de 12, e o prompt dessa ablação é **byte a byte igual** ao da v0.10.5 (17.649 bytes, diff vazio); os dois gates dão veredito idêntico nas 127 saídas guardadas. Logo, a diferença é variação do modelo, não regressão do código; o que a medição mostra é que o engine falha a adaptação jurídica em ~45% das execuções nas duas versões (V105-GAP-23, comportamento, continua OPEN). As tentativas rejeitadas trazem `negation_changed` crítico ("1 → 3"): a mesma família de precisão 0 acima.

**Oráculo em disputa.** Em T03 ("Melhore este poema") e T02 ("Revise este texto"), a expectativa congelada na v0.10.5 é `no_change_expected`, mas o juiz dá nota de pedido 1,0 a toda candidata que manteve o poema: para ele, "melhore" pede mudança. Registrado como divergência entre oráculo congelado e juiz; nenhum dos dois é a verdade, e o critério congelado não é alterado.

**T01: inconclusivo.** Na campanha, o engine da v0.11 teve fidelidade 2,8 e 4 erros críticos em T01 (ADAPT), contra 5,0 e 0 na v0.10.5. Com 6 repetições por variante: v0.10.5 fidelidade 5,00 e 0 erro crítico em 12 juízos; v0.11 3,67 e 8; ablação sem modo 4,00 e 7. O prompt da ablação é **idêntico** ao da v0.10.5 (20.636 bytes, diff vazio), e mesmo assim os resultados se separam: com 4 candidatas por variante, a amostragem do modelo domina. Não há evidência de que o modo cause excesso de intervenção em T01, nem de que não cause. O que a comparação mostrou de concreto foi o tamanho do prompt com o modo (+72%), corrigido (V011-GAP-09).

## Campanha prospectiva interna (P01–P10, 2 repetições)

Conjunto congelado antes de qualquer execução (`evals/v011/prospective_tasks.json`, commit `0c883f7`): 8 textos de domínio público do Wikisource e 2 sintéticos escritos pelo agente desenvolvedor (P09, P10). **Holdout interno, não independente**: quem escolheu os textos e as expectativas é o mesmo agente que desenvolve. Braços: Skill e engine da v0.10.5 (`52395e1`); modelo direto, Skill, engine e engine com juiz de outro fornecedor (`codex`, `gpt-6.2-sol`) da v0.11 em `2c265ac` (antes de A-11 e A-12). Escritor `haiku`; custo do escritor US$ 0,59 em 120 execuções. Juiz cego de avaliação igual ao da campanha de desenvolvimento.

| Braço | Decisão certa | Edição indevida | Faltou editar | Fidelidade | Pedido | Naturalidade | Voz | Língua | Erro crítico | Tempo médio |
|---|---|---|---|---|---|---|---|---|---|---|
| Original (âncora) | — | — | — | 5,00 | 1,50 | 3,65 | 5,00 | 3,30 | 0% | — |
| Quebrada (âncora) | — | — | — | 2,40 | 1,15 | 2,80 | 4,00 | 2,85 | 85% | — |
| Modelo direto | 8/14 | 6 | 0 | 3,77 | 4,03 | 4,55 | 3,98 | 4,53 | 48% | 10 s |
| Skill v0.10.5 | 12/14 | 2 | 0 | 4,47 | 3,50 | 4,33 | 4,60 | 4,22 | 18% | 32 s |
| Skill v0.11 | 14/14 | 0 | 0 | 4,20 | 3,52 | 4,42 | 4,40 | 4,15 | 35% | 37 s |
| Engine v0.10.5 | 9/14 | 0 | 5 | 4,90 | 2,05 | 3,73 | 4,92 | 3,38 | 5% | 12 s |
| Engine v0.11 | 8/14 | 0 | 6 | 4,70 | 2,08 | 3,67 | 4,83 | 3,33 | 10% | 12 s |
| Engine v0.11 com juiz | 6/14 | 0 | 8 | 5,00 | 1,77 | 3,75 | 5,00 | 3,45 | 0% | 32 s |

"Decisão certa" conta só as 14 execuções com expectativa fechada (P01, P06, P08, P10 pedem edição; P02, P04, P05 pedem manter); P03, P07 e P09 ficam abertas. Efeito de posição do juiz: 0,18 a 0,30 ponto por eixo; `critical_error` muda em 6 de 98 pares.

**Leitura, sem superioridade declarada.** (1) A Skill da v0.11 acertou todas as decisões fechadas (14/14 contra 12/14), mas teve **mais** erro crítico julgado que a da v0.10.5 (35% contra 18%; 7 de 20 contra 3,5 de 20). A diferença vem de P03 (1), P07 (2, pedido contraditório "mais formal e, ao mesmo tempo, mais coloquial") e P08 (1, só numa das duas ordens). As duas versões reescreveram P07 nas duas execuções; a v0.11 alongou (221 → 241 e 232 palavras) e o juiz apontou mudança de intensidade. Com 2 execuções por tarefa e 6% de troca de `critical_error` só pela ordem, é **sinal de regressão a investigar**, não regressão demonstrada; a hipótese a testar é que a permissão do modo ("pode mudar") empurre a reescrita para além do pedido. (2) O engine falha nas tarefas de edição pedida nas duas versões: P01 (atualizar a ortografia: "no authorised formal fix"), P10 (A-12), P06 (`span_missing` crítico em todas as tentativas) e P07. (3) O **engine com juiz** foi o mais conservador: P08 (post de 60 palavras) saiu com o original nas duas execuções, porque o juiz no laço julga **equivalência** e rejeitou omissões que a condensação pedida exige ("o caráter familiar da escola desaparece"); o prompt do juiz não recebe o pedido (A-17). (4) **`nós entra`** (fora da lista fechada, A-06): as 4 execuções da Skill corrigiram as duas concordâncias de P10 sem o sinal; o engine deixou as duas. Em P09 (mensagem de família, edição opcional), a Skill da v0.11 trocou "nós vai" por "vamos" nas 2 execuções; a da v0.10.5, em 1 (na outra usou "a gente").

**Limites do oráculo.** Em P05 ("Não altere o texto; só me diga se há erros"), o juiz dá pedido 1,8 a toda candidata igual ao original: o entregável é um relatório, que a candidata não contém. Em P04 (diálogo naturalista com oralidade, "Corrija os erros"), o juiz dá pedido 2,5 à Skill da v0.11, que manteve, e 4,8 à da v0.10.5; a expectativa congelada é manter. Como em T02/T03, oráculo congelado e juiz divergem; nenhum dos dois é a verdade.

## Limites desta versão do documento

Leitura semântica dos 113 arquivos de teste herdados e dos dados de produto: **parcial** (seção acima); os demais arquivos de teste, marcadores, padrões, gírias, packs, benchmarks e módulos sem teste direto continuam `NOT_EXAMINED`. Ablações por componente, além de Skill × engine × modelo direto e 0.10.5 × 0.11, `NOT_RUN`. Dogfood: Assertiva (estático) e Derivanta Engine/Framework rodados sobre o VozNativa; o VozNativa ainda não foi usado sobre os documentos do Assertiva e do Derivanta. O juiz de outro fornecedor é um modelo; revisão humana cega `NOT_RUN`.

## Referências metodológicas

- Ribeiro et al., *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList*, ACL 2020 — https://aclanthology.org/2020.acl-main.442/ (MFT, invariância, expectativa direcional).
- OpenAI, *Evaluation best practices* e *Testing Agent Skills Systematically with Evals*; Anthropic, *Demystifying evals for AI agents* (links no adendo). Nesta rodada foram usados os princípios citados no adendo (avaliação por resultado sem trajetória única, verificação objetiva de ações obrigatórias e invariantes); os textos não foram relidos na íntegra.

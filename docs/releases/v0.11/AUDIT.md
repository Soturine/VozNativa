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

Auditoria semântica dos 104 arquivos de teste herdados, dos dados de produto (marcadores, padrões, gírias, packs), dos benchmarks e dos módulos sem teste direto: `NOT_EXAMINED`. Ablações por componente, além de Skill × engine × modelo direto e 0.10.5 × 0.11, `NOT_RUN`. Dogfood: Assertiva (estático) e Derivanta Engine/Framework rodados sobre o VozNativa; o VozNativa ainda não foi usado sobre os documentos do Assertiva e do Derivanta. O juiz de outro fornecedor é um modelo; revisão humana cega `NOT_RUN`.

## Referências metodológicas

- Ribeiro et al., *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList*, ACL 2020 — https://aclanthology.org/2020.acl-main.442/ (MFT, invariância, expectativa direcional).
- OpenAI, *Evaluation best practices* e *Testing Agent Skills Systematically with Evals*; Anthropic, *Demystifying evals for AI agents* (links no adendo). Nesta rodada foram usados os princípios citados no adendo (avaliação por resultado sem trajetória única, verificação objetiva de ações obrigatórias e invariantes); os textos não foram relidos na íntegra.

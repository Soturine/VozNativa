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
| Testes (`evals/test_*.py`) | 113 | **parcial**: os 9 arquivos `test_v011_*` escritos nesta rodada e os afetados por mudança de contrato; auditoria semântica dos antigos `NOT_EXAMINED` |
| Dados de avaliação (`evals/**` exceto testes) | 375 | **parcial**: `evals/v0105` (tarefas, manifesto, Observatory) usado no replay; demais `NOT_EXAMINED` |
| Benchmarks | 30 | `NOT_EXAMINED` |
| Scripts | 84 | **parcial**: harness live, juiz, qualify, privacy gate, referência da CLI |
| Documentação viva | 63 | **parcial**: `SKILL.md`, guia da CLI, guia da Skill |
| Registros históricos (`docs/releases/**`) | 92 | preservados como registro; lidos os da v0.10.5 que a v0.11 herda |
| Gerados (Observatory) | 7 | a regenerar no CP12 |
| Outros (raiz, plugin, workflow) | 20 | workflow: só `workflow_dispatch` (conferido antes do push) |

Módulos sem nenhum teste que os importe diretamente: `features`, `numerals`, `corpus/prepare`, `corpus/verify`, `__main__`. Todos são usados por código testado (`features` por `profile` e `drift`; `numerals` por `spans`; `corpus/prepare` e `corpus/verify` pela CLI do corpus e pelos scripts que `test_corpus_cli` exercita; `__main__` é a entrada da CLI). Nenhum é código morto; a cobertura é indireta, e cobertura de linha não é cobertura semântica.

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

**Decisão A-02 (implementada, V011-GAP-08):** `DELEGATE_TO_AGENT` para achados `major` sem crítico: com juiz disponível, o engine passa a enviar cada alerta como pergunta contextual ao juiz, com a evidência, em vez de devolver `needs_review` sem consultá-lo; sem juiz, nada muda. Achados `critical` continuam bloqueando (invariantes não são enfraquecidos), mas o **mecanismo** das famílias críticas com precisão baixa (`negation_changed`, `span_added`, `span_missing`) fica `IMPROVE`: a contagem global e o alinhamento por similaridade 0,5 tratam como perda uma negação que passou para a frase vizinha.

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

## Limites desta versão do documento

Auditoria semântica dos 104 arquivos de teste herdados, dos dados de produto (marcadores, padrões, gírias, packs), dos benchmarks e dos módulos sem teste direto: `NOT_EXAMINED`. Ablações por componente, além de Skill × engine × modelo direto e 0.10.5 × 0.11, `NOT_RUN`. Dogfood recíproco com Assertiva e Derivanta Framework/Engine: CP11, `NOT_RUN` até aqui. O juiz de outro fornecedor é um modelo; revisão humana cega `NOT_RUN`.

## Referências metodológicas

- Ribeiro et al., *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList*, ACL 2020 — https://aclanthology.org/2020.acl-main.442/ (MFT, invariância, expectativa direcional).
- OpenAI, *Evaluation best practices* e *Testing Agent Skills Systematically with Evals*; Anthropic, *Demystifying evals for AI agents* (links no adendo). Nesta rodada foram usados os princípios citados no adendo (avaliação por resultado sem trajetória única, verificação objetiva de ações obrigatórias e invariantes); os textos não foram relidos na íntegra.

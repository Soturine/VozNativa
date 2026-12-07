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

Inventário de `git ls-files` em 07/12/2026 (script fora do repositório, reproduzível): 880 arquivos.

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

## Limites desta versão do documento

Auditoria semântica dos 104 arquivos de teste herdados, dos dados de produto (marcadores, padrões, gírias, packs), dos benchmarks e dos módulos sem teste direto: `NOT_EXAMINED`. Ablações por componente, além de Skill × engine × modelo direto e 0.10.5 × 0.11, `NOT_RUN`. Dogfood recíproco com Assertiva e Derivanta Framework/Engine: CP11, `NOT_RUN` até aqui. O juiz de outro fornecedor é um modelo; revisão humana cega `NOT_RUN`.

## Referências metodológicas

- Ribeiro et al., *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList*, ACL 2020 — https://aclanthology.org/2020.acl-main.442/ (MFT, invariância, expectativa direcional).
- OpenAI, *Evaluation best practices* e *Testing Agent Skills Systematically with Evals*; Anthropic, *Demystifying evals for AI agents* (links no adendo). Nesta rodada foram usados os princípios citados no adendo (avaliação por resultado sem trajetória única, verificação objetiva de ações obrigatórias e invariantes); os textos não foram relidos na íntegra.

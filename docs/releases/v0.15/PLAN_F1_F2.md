# Plano congelado da v0.15: F1–F4 (escrito antes da primeira medida nos corpora novos)

Este arquivo entra num commit antes de qualquer medida nos corpora novos e antes de qualquer leitura dos textos deles. Depois desse commit, nada aqui muda. Um desvio, se houver, é registrado no AUDIT da rodada com o motivo, como na I-18.

## Conjuntos

| Papel | Corpus | Regra |
|---|---|---|
| desenvolvimento | os quatro da campanha offline (`fire-trial`, `fire-trial-news`, `fire-trial-literary`, `fire-trial-science`) | já lidos por medidas anteriores |
| conferência nova (`FRESH_HOLDOUT`) | `fire-trial-news-fresh` (120 notícias) e `fire-trial-science-2023` (120 discussões) | `scripts/v015_build_fresh_corpora.py`, commit `b329dc8`, escolhidos por regra mecânica antes de serem baixados |

A conferência nova serve uma vez. Toda mudança de produto feita depois de ler um resultado dela torna esse corpus de desenvolvimento para medidas futuras, e o registro diz isso.

## Ordem

1. F4 e F1 com o código congelado no commit deste plano: nenhuma mudança de produto antes delas.
2. F2 em desenvolvimento (discussões de 2024 e `fire-trial`). Se houver mudança, ela é desenhada só com esses dados.
3. F2 na conferência (discussões de 2023), uma vez, com a mudança já fixada.
4. F3, leitura descritiva.

## F4 — campanha offline em texto nunca visto

`scripts/v0105_offline_campaign.py` sem mudança, `PYTHONHASHSEED=1`, nos dois corpora novos. Medida: linhas corretas sobre o total, como nas campanhas anteriores. Cada linha errada é lida e classificada: falso alarme do `compare` (perturbação benigna marcada), falta real (perturbação que muda sentido e passou) ou falha do oráculo (a perturbação não fez o que dizia). Nenhuma correção entra antes de as duas medidas acabarem.

## F1 — diagnóstico em erros injetados e em texto publicado

Os oito injetores da I-18 (`scripts/experiments/v013_injected_errors.py`), sem mudança, com a semente 18 e no máximo 40 por tipo e corpus, aplicados aos dois corpora novos e, como linha de base no código de hoje, aos quatro de desenvolvimento. Medidas: recall por tipo com intervalo de Wilson e os sinais dos tipos medidos no texto como publicado. Cada sinal é lido e classificado como deslize real ou falso alarme.

Leitura do resultado, fixada agora:
- o recall de conferência dentro do intervalo de Wilson do desenvolvimento confirma a I-18 em texto novo;
- um recall abaixo do intervalo, ou um falso alarme em texto publicado de um padrão que o desenvolvimento não tinha, é registrado como limite. Não há correção nesta rodada sem um terceiro conjunto em que conferir;
- "nós" e o verbo depois de clítico seguem como limites conhecidos. Nenhuma lista nova (arquitetura guiada pelo agente).

## F2 — cautela reescrita de forma legítima

Pergunta: uma reescrita que mantém a força da cautela faz o `compare` reprovar o texto (`fail`)? `review_required` é aceitável, porque pede o juízo do agente. Reprovar uma reescrita legítima é falso alarme, porque empurra o agente a desfazer uma boa edição.

Geradores (`scripts/experiments/v015_legit_hedge.py`). Em cada item vale a primeira ocorrência de cada tipo:

| Tipo | Troca | Marcadores |
|---|---|---|
| `evidential_swap` | sugere/sugerem/sugeriu/sugeriram ↔ indica/indicam/indicou/indicaram | os dois lados na lista |
| `evidential_outside_list` | sugere(m)/indica(m)/sugeriu/indicou + "que" → aponta(m)/apontou + "que" | o novo fora da lista |
| `modal_to_talvez` | pode ser/estar → talvez seja/esteja; podem ser/estar → talvez sejam/estejam (não depois de "não" ou "nem") | os dois lados na lista |
| `possibility_paraphrase` | é possível que → pode ser que | os dois lados na lista |
| `parece_outside_list` | parece/parecem + ser/estar/ter → aparenta/aparentam + o mesmo verbo | o novo fora da lista |

Medidas, por tipo, corpus e divisão: `fail`, `review_required`, `no_deterministic_issues`, e os códigos que dispararam.

Regra de aceite de uma mudança no `compare`, toda ela obrigatória:
1. o falso `fail` cai na conferência (2023), e não só no desenvolvimento;
2. o experimento da 0.13 (`v013_hedge_removal.py`) continua pegando todos os casos que pegava (status diferente de `no_deterministic_issues`) nos dois corpora dele. Cada caso que passe de `fail` a `review_required` é listado;
3. a campanha offline nos seis corpora não perde linha;
4. a suíte completa passa.

Uma mudança que não cumpra as quatro não entra, e o resultado fica registrado como medida.

## F3 — edições propostas pelo planner nas discussões de 2024

Itens com `plan == edit` (37 de 120 na campanha `v014-a2c`). Para cada frase com operação diferente de `keep`, leio a frase e o motivo e classifico pela rubrica abaixo, fixada agora:
- `justified`: o problema nomeado existe na frase, e um editor de artigo científico o corrigiria sem pedido;
- `debatable`: o padrão existe, mas é escolha de estilo aceita no gênero;
- `unjustified`: o padrão não existe na frase ou é convenção do gênero (por exemplo, a cadeia nominal de um termo técnico);
- `meaning_risk`: editar como o motivo sugere poria em risco uma cautela, um termo, um número ou uma citação.

A leitura é feita por modelo, não por pessoa: é descritiva e não sustenta afirmação de qualidade.

Regra de ação fixada agora: se `unjustified` + `meaning_risk` forem metade ou mais das frases e se concentrarem num motivo, abro uma proposta para o gênero acadêmico sem pedido (o motivo vira sugestão, não ação). Ela só entra se a mesma leitura nas discussões de 2023, feita depois de fixada a proposta, mostrar a mesma concentração e se a campanha offline não perder linha. Senão, fica registrada como medida.

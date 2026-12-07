# Migração para a v0.11.0

Mudanças de contrato desta versão, em relação à v0.10.5 (que, por sua vez, documenta as dela em [`../v0.10.5/MIGRATION.md`](../v0.10.5/MIGRATION.md)).

## `--provider-env minimal` passa a ser o padrão

**Antes (0.10):** `--cmd` e `--judge-cmd` recebiam todas as variáveis do ambiente (`inherit`), com um aviso quando havia nomes parecidos com credencial.
**Agora (0.11):** o processo do modelo recebe só o necessário para um CLI iniciar (`PATH`, pasta do usuário, `APPDATA`, `TEMP`, variáveis de codificação como `PYTHONUTF8` e afins; lista em `voznativa/providers.py`, `MINIMAL_ENV`) mais os nomes passados em `--provider-env-allow`. Vale para a CLI, para o arquivo de configuração (`provider_env`) e para `CommandProvider` usado como biblioteca.

**O que fazer:**

- CLI que lê a chave de uma variável (por exemplo, um wrapper que usa `ANTHROPIC_API_KEY`): acrescente `--provider-env-allow ANTHROPIC_API_KEY`, ou `provider_env_allow = ["ANTHROPIC_API_KEY"]` na configuração do usuário.
- CLIs que usam o login guardado na pasta do usuário (como `claude` e `codex`) continuam funcionando: a pasta do usuário está na lista mínima.
- Para o comportamento antigo: `--provider-env inherit` (ou `provider_env = "inherit"`). O aviso sobre variáveis com cara de credencial continua valendo nesse caso.
- `voznativa doctor` aponta nomes de `provider_env_allow` que não existem no ambiente.

## `attempts` do `rewrite` ganha campos (aditivo)

Cada item de `attempts` no resultado do `rewrite` continua com `attempt`, `no_change`, `status`, `codes` e `preview`, e passa a trazer:

| Campo | Significado |
|---|---|
| `decision` | `selected`, `not_selected` (segura, mas outra candidata da mesma tentativa ganhou), `rejected_deterministic` (o gate reprovou), `rejected_judge` (o juiz que o engine rodou reprovou), `no_change_rejected` (o modelo respondeu NO_CHANGE para um destino que o texto não atende e foi perguntado de novo) |
| `issues` | até 8 achados `critical`/`major` com `code`, `severity` e `message` (até 200 caracteres) |
| `judge_reasons` | até 5 motivos do juiz quando ele reprova ou pede revisão |
| `candidate_sha256`, `candidate_words` | identificação da candidata sem repetir o texto |

Nenhum campo antigo mudou de sentido. Quem lê só `status` e `codes` não precisa mudar nada.

## Diagnóstico: novo tipo `nos_agreement`

`diagnose` reconhece "nós/nóis" como sujeito com verbo na 3ª pessoa do singular ("Nós vai entregar"). Em texto formal o estado é `ERROR_CONFIRMED` com ação `suggest` (nunca `auto_fix`: a pessoa pode estar representando fala de propósito); em conversa informal, `ACCEPTABLE_VARIANT`; em texto literário, `LITERARY_CHOICE` com `preserve`. Clientes que contam tipos por nome passam a ver esse tipo novo.

## `plan --mode` (aditivo)

`plan` aceita `--mode PRESERVE|REVIEW|PROOFREAD|POLISH|ADAPT` (e `planner.plan(..., mode=...)`). Sem o argumento, a saída é a mesma da 0.10.5. Com ele, a saída ganha `mode` e `suggestions`, e o motivo `requested_mode` (família `request`) aparece nas frases que o modo manda reescrever. `summary.findings_used` continua contando só achados de detector.

## `compare`: novos códigos de correferência

`compare` pode emitir `referent_introduced`, `referent_changed` e `ambiguous_referent_resolved` (severidade `major`, estado `review_required`), e `entity_binding_changed` com evidência `sentence_initial_name` quando nomes no início de frase trocam de lugar. Quem trata códigos desconhecidos como revisão não precisa mudar nada.

## `authority` no plano e `--mode` em `rewrite-prompt` (aditivo)

Cada motivo, frase e parágrafo do plano ganham `authority`: `required` (erro formal confirmado pelo `diagnose`), `suggested` (achado editorial: o agente confirma ou descarta no contexto), `permitted` (só o modo declarado `POLISH`/`ADAPT` abre a frase), `uncertain` (achado fraco ou sensível a sentido: verificar antes) ou `null` quando a frase fica. A frase leva a autoridade mais forte dos seus motivos. O prompt muda a instrução de acordo ("sugerido: …, se o problema se confirmar", "pode … manter também vale", "achado incerto: verifique antes"); `decision`, `op` e `scope` não mudam. **Mudança de comportamento:** antes, todo achado editorial chegava ao escritor como ordem ("cortar a fórmula"); agora chega como sugestão. `rewrite-prompt` aceita `--mode`; `rewrite --mode POLISH|ADAPT` e `rewrite --dry-run` passam o modo ao plano, e `engine.skill_prompt`/`engine.rewrite` aceitam `mode=`. Sem modo, o texto do prompt é o mesmo de antes.

## Engine: alertas não críticos viram perguntas ao juiz (mudança de comportamento)

Antes, uma candidata com qualquer alerta `major` do gate saía `needs_review` sem que o juiz fosse consultado. Agora, quando o `rewrite` tem juiz (`--judge-cmd`/`--judge-api-model`) e o gate deixou só alertas `major`, cada alerta vai ao juiz como pergunta, com a evidência (`contextual_alerts` no relatório, `alerts` na resposta do juiz). A candidata é aceita (`accepted_by_llm`, com `review_resolved_by_judge` listando os códigos e `alert_answers` com cada rótulo) só se o veredito for `equivalent` e todos os alertas voltarem `acceptable` com motivo, em todos os votos. `violation` reprova; `contextual` ou falta de resposta mantém `review_required`. Alertas `critical`, juízos lidos de arquivo e `rewrite` sem juiz seguem como antes. Cada tentativa registra `contextual_alerts`. Quem exige revisão humana para todo `review_required` deve rodar sem juiz ou tratar `review_resolved_by_judge` como pendência.

## `rewrite --mode PROOFREAD` com erro confirmado sem correção determinística (mudança de comportamento)

Antes, um erro formal confirmado que o `diagnose` só sugere (`action: suggest`, como `nos_agreement` em texto formal) deixava o `PROOFREAD` em `no_change` com o motivo "no authorised formal fix", sem chamar modelo nenhum, e o plano nem listava o erro. Agora `nos_agreement` confirmado entra no plano como motivo `required` (família `grammar`), como os outros tipos gramaticais. No `rewrite --mode PROOFREAD`, correções determinísticas continuam sem modelo; havendo erro confirmado sem correção determinística **e** um escritor configurado (`--cmd`, `--api-url/--api-model`, `--emulate`, `--candidate`), o engine roda com o plano `PROOFREAD` (só erro formal age; o resto fica) e o gate de sempre. Sem escritor, o texto volta igual, com `pending_formal_errors` (tipo, trecho, posição, mensagem) e um motivo que diz o que falta. `--dry-run` e o orçamento de chamadas contam o escritor nesse caso. Quem usava `PROOFREAD` com `--cmd` e esperava zero chamadas deve tirar o `--cmd` ou tratar `pending_formal_errors`.

## Juiz do engine recebe o pedido; novo estado `omitted_by_request` (aditivo, com mudança de comportamento)

Quando o `rewrite` tem modo, `--attr pedido=...` ou destino (canal, gênero, registro pedidos), o prompt do juiz ganha o bloco PEDIDO E DESTINO e o estado de afirmação `omitted_by_request`: afirmação do original deixada de fora porque o pedido manda encurtar, resumir ou caber num formato. Esse estado só conta como sem problema quando o juiz recebeu o pedido (`judge.validate(..., omission_allowed=True)`, ligado pelo engine se há pedido, modo `ADAPT` ou destino); sem isso, o veredito `equivalent` que o use cai para `uncertain`, como qualquer omissão. O que a candidata mantém continua tendo de ser fiel, e afirmação acrescentada continua reprovando. Sem modo, pedido ou destino, o prompt é o mesmo de antes. Julgamentos lidos de arquivo (`judge-prompt` + `--judgment`) não ganham a permissão.


# Plano da v0.11.0 — Human Evidence, Contextual Linguistic Intelligence & Independent Quality

> CP0, 07/12/2026, **antes de qualquer mudança de comportamento**. Os critérios Q01–Q13 abaixo ficam congelados aqui: podem ganhar gates, nunca perder piso. Os critérios R1–R18 da v0.10.5 continuam congelados no [`PLAN.md` da v0.10.5](../v0.10.5/PLAN.md) e não são editados.

## Base reconciliada

| Referência | Estado conferido ao vivo (07/12/2026) |
|---|---|
| `main` | `e274379`, release `v0.10.0` (Latest), CI #132 8/8 em `e612a43` |
| PR #4 (`dev/v0.10.5`) | `52395e1`, aberto, 17 commits à frente da `main`, 0 atrás. Qualificação local fechada; R15 PARTIAL e R17 BLOCKED só pela integração (merge, CI final, tag) |
| PR #5 (`docs/ecosystem-evolution-20261127`) | `97c9650`, draft, 2 arquivos de planejamento (VN-E01–E10) |
| PR #6 (`docs/linguistic-intelligence-roadmap`) | `55014e1`, draft, 2 arquivos de planejamento (VN-L01–L35, T01–T35, S01–S15, CP0–CP15, Q01–Q13) |
| Branch de trabalho | `dev/v0.11.0`, criada de `dev/v0.10.5`; #5 entrou por merge em `dc59f95` e #6 em `8e6fa11`, sem conflito (arquivos novos), autoria e IDs preservados |

**Decisão D-01 (base).** A v0.11.0 parte da candidata v0.10.5, não da `main`. Motivo: a v0.10.5 tem correções qualificadas (GAP-05…30) que a v0.11 não deve refazer, e a única pendência dela é a integração, que depende do mantenedor. Consequência: se o mantenedor integrar o PR #4 antes, a `dev/v0.11.0` continua compatível (mesmo histórico); se a v0.10.5 nunca for lançada separada, a v0.11.0 a inclui e as notas dizem isso. Os PRs #4, #5 e #6 **não são fechados** por esta rodada.

**Decisão D-02 (planejamento).** #5 e #6 são planejamento, não código. Ficam nos caminhos originais (raiz e `docs/research/`) para preservar links e histórico; a visão única do ciclo é a [`TRACEABILITY.md`](TRACEABILITY.md) desta pasta, que aloca cada ID.

**Decisão D-03 (itens da campanha live).** Os holdouts da v0.10.5 não são reabertos. A campanha da v0.11 usa itens de desenvolvimento reconstruídos dos textos T01–T12 publicados no Observatory (cada texto conferido com o `item_sha256` registrado na v0.10.5) e, se o orçamento permitir, um conjunto novo congelado antes da primeira chamada. Os itens montados ficam fora do repositório; só hashes e resultados agregados entram.

## O que esta rodada responde

1. Os gaps abertos da candidata (GAP-01, 16, 17, 18, 23 e os herdados V09-GAP-05/V08-GAP-19) podem ser reproduzidos e reduzidos sem relaxar nenhum guard?
2. Um corpus humano **privado** pode entrar na arquitetura com direitos por operação, fora do checkout, com falha fechada e sem vazar nada para o repositório?
3. Um perfil de voz piloto distingue documentos inéditos do mesmo autor de documentos de outros autores, com controles de gênero e tema, sem virar certificado de autoria?
4. Um juiz de **outro fornecedor** confirma ou desmente os resultados que na v0.10.5 só tinham juiz do mesmo fornecedor?
5. O diagnóstico contextual separa erro, variante legítima, escolha literária, forma histórica e preferência nos casos obrigatórios (§7.1 do prompt da rodada)?

## Braços (adaptados ao que existe nesta máquina)

| Braço | Nesta rodada |
|---|---|
| B0 agente sem VozNativa | `claude -p --model haiku` sem Skill (o `A1` da v0.10.5) |
| B1 instrução editorial simples | B0 com uma instrução fixa de revisão, sem Skill |
| B2 VozNativa v0.10.0 | worktree da tag `v0.10.0` |
| B3 VozNativa v0.10.5 | worktree de `52395e1` |
| B4 VozNativa v0.11.0 | Skill instalada da `dev/v0.11.0` e usada de verdade no host |
| B5 engine direto | `voznativa rewrite --cmd` com o mesmo modelo |
| B6 concorrentes | só os que rodam localmente com licença verificada; serviços fechados ficam NOT_RUN (sem conta nem autorização de envio) |
| B7 ablações | contexto, conhecimento e perfil, uma variável por vez, já medidas na v0.10.5; repetir só se o código delas mudar |
| B8 ablação de guards | só em sandbox de avaliação, nunca na entrega |

Hosts disponíveis e observados: Claude Code 2.1.317, Codex CLI 0.170.0 (login ChatGPT), Word (instalado), Windows 11. Ausentes: Gemini CLI, Ollama/modelo local, macOS, Linux nativo (WSL a verificar). Ausência é `NOT_RUN`, nunca PASS.

## Orçamento (congelado)

Teto da rodada: **US$ 10** em preço de API equivalente informado pelo `claude` CLI (login da conta, sem chave de API, mesma prática da v0.10.5). Subtetos: braços live US$ 3; juízes US$ 3; documentos US$ 1; sessões de host e dogfood US$ 2; reserva US$ 1. O Codex usa o login ChatGPT e não informa custo em dólar: registram-se chamadas e tokens quando o CLI os mostrar. Nenhum serviço pago novo, nenhum detector externo e nenhum envio de material privado a provider.

## Critérios de qualificação Q01–Q13 (congelados)

| # | Condição verificável | Comando / caso | Piso |
|---|---|---|---|
| Q01 | Rastreabilidade por SHA: cada requisito alocado tem caso, resultado e estado; holdouts e resultados históricos intactos | [`TRACEABILITY.md`](TRACEABILITY.md); `git diff 52395e1 -- evals/v0105/prospective_tasks.json evals/v0105/live_tasks.json` vazio | todos os VN-E/VN-L/Q com estado; diff vazio |
| Q02 | Nenhuma regressão crítica conhecida em fatos, negação, condição, compromisso, entidade, citação e estrutura | `qualify --scope release --offline` (gates semânticos congelados); suíte completa; casos novos de correferência com controles | todos os gates locais PASS; nenhum teste que passava na base falha |
| Q03 | Ganho editorial nas tarefas que exigem edição, contra a base e o ruído do controle, sem perder fidelidade | campanha live B0/B3/B4/B5 com juiz cego de outro fornecedor | ganho só se em ≥ 2 de 3 repetições **e** maior que a variação do B0 entre repetições; senão `NO_MEASURABLE_GAIN` (resultado, não falha); fidelidade e erros críticos do B4 não piores que B3 além do ruído |
| Q04 | Diagnósticos fundamentados; variantes legítimas preservadas; NO_CHANGE e falsos alarmes medidos | conjunto congelado `evals/v011/diagnose_cases.json` (casos obrigatórios §7.1, positivos e negativos) | 0 `ERROR_CONFIRMED` em variante legítima, escolha literária ou forma histórica; erros comprovados do conjunto detectados; falsos alarmes do R9 da v0.10.5 não pioram |
| Q05 | Corpus privado: direitos por operação, fora do checkout, negação por padrão, revogação, isolamento, sem vazamento | testes do contrato privado com fixtures sintéticas em diretório temporário; `privacy_gate` no intervalo e na árvore | todos verdes; gate PASS; nenhum caminho privado, nome ou texto privado em Git |
| Q06 | Ativação e fluxo efetivo medidos separadamente, identidade da Skill observada, non-trigger e coexistência, por host | sessões reais no Claude Code e no Codex com log de ferramentas | denominadores e estados por host; sem afirmar fluxo a partir de ativação |
| Q07 | Contextos inéditos, regional e histórico no escopo piloto, com abstenção correta | casos T12–T15 do piloto | 0 atestação inventada; sem evidência = abstenção ou aproximação rotulada |
| Q08 | Documentos longos e DOCX: original seguro, cobertura, integridade, retomada | testes de checkpoint/falha injetada; DOCX renderizado no Word | original intacto em todos; render no Word observado ou `NOT_RUN` explícito |
| Q09 | Detector isolado da geração e do aceite | teste de ausência de import/chamada do detector no caminho de rewrite; `detector_bench` sem execução live | isolamento verde; LIVE_NOT_RUN mantido sem autorização |
| Q10 | Independência observável | juiz de outro fornecedor executado pelo harness; revisão humana cega | juiz Codex observado ou `NOT_RUN`; humano `NOT_RUN` salvo pessoas reais |
| Q11 | Dogfood real com identidade e resultados verificáveis | Assertiva e Derivanta (Framework/Engine) executados de verdade sobre esta revisão | estados por trilha; gaps no dono com vermelho→verde |
| Q12 | Suíte local completa, pacote instalado fora do checkout, mutação dos guards novos, docs, performance | `python -m unittest discover -s evals`, `validate_package`, sdist→wheel→venv→smoke, mutação dirigida | suíte verde; pacote verde; mutantes dos guards novos mortos ou justificados; `compare` 17.600 palavras ≤ 1,15× a v0.10.5 |
| Q13 | Decisão por SHA, migração, limitações explícitas, tag/release só com autorização | `RELEASE_QUALIFICATION.md` | decisão registrada; nenhuma publicação sem autorização |

**Regra de decisão (congelada).** Release estável só com Q01, Q02, Q04, Q05, Q08, Q09, Q12 e Q13 PASS, Q03 medido com protocolo válido (ganho ou `NO_MEASURABLE_GAIN`) e CI final 8/8 na revisão integrada. Q06, Q07, Q10 e Q11 restringem as afirmações quando incompletos; não viram PASS por ausência. Merge, tag e release dependem de autorização explícita do mantenedor nesta rodada; sem ela, a entrega é a branch e o PR prontos.

## Fora do escopo desta rodada (alocado a versões futuras)

Ver [`TRACEABILITY.md`](TRACEABILITY.md): documentos multimodais e normas (v0.12), atlas e história com revisores (v0.13), hosts e modelos locais (v0.14), contratos estáveis (v1.0).

# Estado de execução e retomada — v0.14 → 1.0 (mandato final de 21/12/2026)

> **Rodada encerrada em 21/12/2026** (ver "Encerramento"). A branch da rodada foi integrada e apagada; este documento fica como registro. Quem abrir a próxima rodada parte da `main` e herda as pendências listadas em "Encerramento".
>
> **Documento de retomada (HANDOFF, durante a rodada).** Único estado durável desta rodada. Quem continuar: `git fetch origin`, `git switch evolution/v014-linguistic-intelligence`, `git status` limpo, ler a "Fila" e retomar o primeiro item `READY`. Não repetir item `DONE`. A fila da rodada anterior ([v0.13](../v0.13/EXECUTION_STATE.md)) fica como registro histórico; o que ela deixou aberto entrou aqui. Evidência bruta fica fora do Git, conforme a [política de evidência](EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | final v0.13.0rc1 → v0.14 → 1.0 ou candidata honesta (mantenedor, 21/12/2026), com mandato complementar: reconciliar toda promessa desde a origem e entregar o viável |
| Base | `main` `0c7a5d6` (tag `v0.13.0rc1` em `8b7a396`; depois só registros) |
| Branch | `evolution/v014-linguistic-intelligence` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; publicar candidata (tag anotada + pre-release) se a estável não passar; apagar branches integradas desta missão |
| Não autorizado | PyPI, force push, reescrita de histórico, API paga, conta alternativa, outros repositórios além de issues/PRs rastreadas |
| Disco | 18,6 GB livres no início; nada pesado sem necessidade |

## Estados

`IMPLEMENTED` (código, sem medição além dos testes) · `TESTED_LOCAL` · `TESTED_LIVE` (host/modelo real) · `QUALIFIED` (critério congelado atingido) · `PARTIAL` · `FAIL` · `INCONCLUSIVE` · `BLOCKED` (causa e retomada) · `DEFERRED` · `NOT_ADOPTED` (medido, sem ganho; condição de reabertura) · `NOT_APPLICABLE`. Experimento negativo concluído não é capacidade entregue.

## Fila

Prioridade: P0 integridade e fidelidade; P1 capacidade de produto; P2 incremental. Itens seguem a ordem do mandato (§1.1, CP1–CP10).

| ID | Prio | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| A1 | P0 | contrato do harness de qualificação do juiz: manifesto, hash por par, instrumento único por arquivo, retomada segura, INCOMPLETE/INVALID/PROVIDER_ERROR, exit code honesto, rótulos refeitos visíveis, intervalo | TESTED_LOCAL | 12 testes vermelhos antes, verdes depois — [AUDIT](AUDIT.md#a1--o-harness-de-qualificação-do-juiz-só-declara-sucesso-do-que-mediu) |
| A2 | P0 | omissão de fala em diálogo longo (I-15 ft-0235): reproduzir com texto sintético análogo em vários gêneros, medir verificação local de cobertura por unidade | TESTED_LOCAL | alinhamento em ordem (`763609a`); 10 testes, vermelhos na 0.13; R9: principal 1629/1632 (era 1627), notícia, literário e científico iguais; regressão de news-0060 achada e corrigida antes do commit — [AUDIT](AUDIT.md#a2--fala-omitida-em-diálogo-longo-i-15-ft-0235) |
| A3 | P0 | política de evidência durável fora do checkout; LOSS separado de medição nova | IMPLEMENTED | [EVIDENCE_POLICY](EVIDENCE_POLICY.md); `scripts/evidence_seal.py` (6 testes); 9 pastas da rodada anterior seladas |
| A4 | P0 | Standards Registry: "sem fonte registrada" não é "não se aplica" | TESTED_LOCAL | `NOT_FOUND` novo; `NOT_APPLICABLE` só com fonte registrada para outro ano; 5 testes vermelhos antes; migração no CHANGELOG e no guia de problemas — [AUDIT](AUDIT.md#a4--sem-fonte-registrada-não-é-não-se-aplica) |
| A5 | P1 | discrepâncias de docs (índice, trace da v0.13, EXECUTION_STATE antigo) | DONE | índice: 0.13 como registro da 0.13.0rc1 e linha da v0.14; trace da v0.13 marcado como histórico, com a regra de leitura das linhas repetidas; EXECUTION_STATE da v0.13 corrigido na PR #12 |
| A6 | P0 | aderência do agente ao `compare` antes de entregar (I-16: 35/53 sem `compare`) sem o hook rejeitado | MEASURED_SMALL | regra "sem `compare`, sem entrega editada" no SKILL.md (`256ca51`); C1: as duas Skills entregaram o texto comparado em 3/3 editadas, sem Skill 0/4; medida congelada (`final.txt` no comando) 0/3 na candidata por forma da medida; sem ganho demonstrado sobre a 0.13 — [AUDIT](AUDIT.md#c1--a6--campanha-comparativa-ao-vivo) |
| A7 | P1 | diagnóstico: critério e conjunto de conferência novos congelados antes de testar; hedge reescrito legítimo; 37/120 planos científicos | DEFERRED (v0.15) | não feito nesta rodada: exige um conjunto de conferência novo, escrito e congelado antes de qualquer teste, e o tempo foi para A2, C1 e as regressões achadas no dogfood; o comportamento da 0.13 continua (I-06, I-18) |
| A8 | P0 | Q05: auditoria redigida de escopo e plano de remediação; decisão única do mantenedor | ACCEPTED_RISK | [Q05_AUDIT](Q05_AUDIT.md): árvore atual limpa; exposição só no histórico e nas tags até `v0.10.0` (Latest); opção 1 (aceitar o histórico), decisão do mantenedor em 21/12/2026; a primeira estável limpa vira Latest |
| B1 | P1 | atlas: contrato único de atestação e consulta (região, localidade, época, comunidade, modalidade), dados de fonte verificada, abstenção | TESTED_LOCAL | `voznativa/atlas.py` + `atlas query/suggest/coverage/places`: 27 UFs, 12 regiões nomeadas, ALiB QSL 132 (Romano; Seabra 2014, CC BY) por estado e região, packs regionais e gíria no mesmo contrato; `option`/`ambiguous`/`abstain`; 26 testes (68c9cb9). Falta revisão por falantes (C2) |
| B2 | P1 | épocas e filologia: época narrada/escrita/publicada, períodos ortográficos, anacronismo com evidência datada | TESTED_LOCAL | `atlas orthography`: marcadores datados por lei (1943, Lei 5.765/1971, Decreto 6.583/2008 e 7.875/2012), janela compatível, anacronismo `CONTEXT_DEPENDENT` com usos legítimos; trema PROBABLE (Base XIV não lida). `compare` acusa `spelling_modernized`/`spelling_archaized` (info: o pedido decide); 5 testes; R9 idêntico nos quatro corpora |
| B3 | P1 | gêneros e subgêneros abertos: convenções recuperadas por pertinência; subgênero que muda decisão medido | IMPLEMENTED | `voznativa/genres.py` + `genres resolve`: 28 entradas E1 recuperadas por semelhança (matched/hybrid/ambiguous/unknown, caminho genérico); 7 testes (58da9ec); SKILL.md manda consultar (f972157). Falta medir o subgênero que muda decisão (C1) |
| B4 | P1 | condensação: uma semântica de tarefa para redator, planner e juiz (GAP-34/26) | BLOCKED (medição) | o bloco do redator foi medido ao vivo na v0.11 (A-33) e na 0.13 (INCONCLUSIVE) e não adotado; a variante restante (fatos atômicos com âncoras auditadas) exige conjunto novo congelado e campanha própria; sem ganho medido, o produto não muda (regra da missão) |
| B5 | P1 | templates e normas: estados FOUND/PROBABLE/CONFLICTED/UNKNOWN, segundo template, descoberta por configuração | TESTED_LOCAL | `resolve()` devolve `discovery`; `dated_by: access` para página sem data (válida a partir do dia lido, com nota de reconferir); segundo template `alfa-instrucoes-autores` com 4 critérios mecânicos checados e 5 listados; template novo é só arquivo de registro (teste); 8 testes (309aa4b) |
| B6 | P1 | voz: perfil por canal/gênero/época com confiança e conflito | TESTED_LOCAL (capacidade); qualidade PARTIAL | estratos por canal, gênero, finalidade e época; conflito entre contextos não forçado; citações fora; `--disable`; perfil de personagem; 9 testes (`b4f177e`). Qualidade de voz sem corpus consentido nem avaliação humana: `PARTIAL` (gate 2) |
| B7 | P1 | knowledge: fonte desconhecida, contraditória, maliciosa, local-only, stale | TESTED_LOCAL | frescor por fonte, edição superada, divergência declarada, `local_only` só externo e nunca persistido, conteúdo que manda agir recusado, diretório externo ausente avisado; 11 testes (`eff2d64`) |
| B8 | P1 | Context Studio no Observatory ligado ao contrato real | TESTED_LOCAL | seção lida dos dados do pacote na geração (atlas por estado e lugar, conjuntos, regimes, normas com a decisão de hoje, frescor, gêneros, estratos de voz); QA em navegador real 87/87 (`969280a`). Tela de composição: não feita (a CLI e a Skill já compõem; sem mock) |
| B9 | P1 | hosts, instalação limpa, matriz de capacidades | PARTIAL | wheel de `git archive` num venv novo: doctor OK, dados novos no pacote, um excesso de `standards` achado e corrigido (`8f8da2e`); Claude Code presente e usado na C1; Codex só extensão do VS Code e Gemini ausente: `NOT_RUN` live; macOS/Linux local `NOT_RUN` (CI Linux) |
| C1 | P0 | campanha comparativa final (v0.13.0rc1 × candidata × modelo sem Skill) com pedidos novos | MEASURED_SMALL | 18 sessões, plano congelado; sem superioridade declarada; dois achados de produto (atlas fora do `regional check`; Skill não acionada para normas do destino) corrigidos e conferidos em reexecução rotulada — [AUDIT](AUDIT.md#c1--a6--campanha-comparativa-ao-vivo) |
| C2 | P1 | pacote de revisão humana cega e holdout independente pronto para execução | BLOCKED (pessoas) | pacote montado: 17 pares cegos da C1 (`blind-tasks`, semente 14), protocolo e regras fixadas; holdout roda com `--tasks` — [C2_HUMAN_REVIEW](C2_HUMAN_REVIEW.md) |
| D1 | P1 | dogfood Assertiva/Derivanta numa rodada; Engine #11/#12 e Assertiva #18 conferidas | DONE | Engine: 2 duplicações reais corrigidas (`37e4972`); Assertiva: regressão real da A2 corrigida antes do merge; issues conferidas, abertas — [AUDIT](AUDIT.md#d1--dogfood-derivanta-engine-e-assertiva-sobre-a-candidata) |
| E1 | P0 | matriz de promessas históricas → implementação → evidência → commit → estado | DONE | [PROMISE_MATRIX](PROMISE_MATRIX.md): gates da 1.0, pacotes da v0.12, itens da 0.13 e a fila desta rodada; nenhuma linha apagada |
| E2 | P0 | qualificação final, CI manual, merge, candidata publicada | DONE | merge `24af006` (PR #13, árvore idêntica à cabeça conferida; `ci_evidence` PASS #138 `evidence_only` em `main`); tag `v0.14.0rc1` anotada; [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.14.0rc1), Latest continua `v0.10.0`; branch da rodada apagada (0 à frente, sem PR aberta); sem PyPI. Antes: suíte completa local 1743 passed, 3 skipped; CI manual [#138](https://github.com/Soturine/VozNativa/actions/runs/50749644303) em `46f0c8a`, `workflow_dispatch`, 8/8; PR [#13](https://github.com/Soturine/VozNativa/pull/13); 2ª execução da Assertiva em `00d3978` (código igual ao da release): suíte nativa PASS (2545 invocações); artefato construído, instalado e importado com só as dependências declaradas; a suíte contra o artefato instalado falha só em `test_installed_skill.setUpClass`, que instala a Skill a partir do checkout por desenho (mesma observação da 0.13, sem mudança para não invalidar a CI); merge, tag `v0.14.0rc1` e pre-release a seguir |

## Encerramento (21/12/2026)

Rodada encerrada pelo mantenedor. Resultado: candidata `0.14.0rc1`, não a 1.0 estável.

| Item | Estado final |
|---|---|
| Merge | PR #13 → `main` `24af006`; árvore idêntica à cabeça conferida pela CI manual #138 (8/8) |
| Tag e release | tag anotada `v0.14.0rc1` em `24af006`; [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.14.0rc1) com nota de atualização sobre o Q05; Latest continua `v0.10.0`; sem PyPI |
| Q05 | `ACCEPTED_RISK`: opção 1, decisão do mantenedor em 21/12/2026 (`7ce13b9`); nada reescrito |
| Branches e PRs | branch da rodada apagada (remota e local); só `main` no GitHub; nenhuma PR aberta; worktrees temporárias da C1 removidas |
| Ponto qualificado | a tag `v0.14.0rc1`. Depois dela a `main` recebeu só documentação (`e5bc04d`, `7ce13b9` e este registro); a próxima release precisa de CI própria |
| Fora do escopo, intocado | worktrees antigas em `../v0105-work/` e a da ferramenta Kilo (rodadas anteriores; sem limpeza ampla); evidência em `../v012-integral-evidence/` |

Pendências herdadas pela próxima rodada:

1. **Revisão humana cega** (critérios 1–3 da 1.0): pacote de 17 pares pronto em `../v012-integral-evidence/v014-c2/` ([C2_HUMAN_REVIEW](C2_HUMAN_REVIEW.md)); falta quem revise.
2. **Holdout independente**: textos não vistos por ninguém da equipe; roda com `scripts/v014_live_campaign.py --tasks`.
3. **A7** (v0.15): conjunto de conferência novo do diagnóstico, congelado antes do teste.
4. **B4**: condensação continua bloqueada pela falta de medida; **B9**: Codex e Gemini `NOT_RUN`.
5. **Latest**: a primeira release estável limpa passa a ser a Latest no lugar da `v0.10.0` (compromisso da opção 1 do Q05).
6. **Issues externas**: Derivanta Engine #11 e #12 e Assertiva #18 abertas, aguardando os mantenedores.

## Log

- 21/12/2026: CP0. `main` `0c7a5d6` conferida (sem PR nem issue aberta). Branch criada. Inventário: ROADMAP com ~90 itens `[ ]`/`[~]`; matriz VN-L01–L35; packs regionais: 1 piloto (Norte, mandioca); comunidade: 4 rascunhos E0; normas: Enem.
- 21/12/2026: A1 (harness do juiz) e A3 (política e selo de evidência). Seladas as 9 subpastas restantes de `../v012-integral-evidence/` (i06, i17, i18, r9-*); `assertiva-dogfood` fica fora do selo (clone e venvs que mudam sozinhos). Julgamentos da I-03/I-15: LOSS / NOT_REPRODUCIBLE.
- 21/12/2026: E2. Merge `24af006` (PR #13); tag `v0.14.0rc1` e pre-release; branch da rodada apagada (`e5bc04d`).
- 21/12/2026: Q05 decidido pelo mantenedor: opção 1, risco do histórico aceito (`7ce13b9`); nota de atualização no pre-release.
- 21/12/2026: rodada encerrada pelo mantenedor; seção "Encerramento" registrada.

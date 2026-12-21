# Estado de execução e retomada (rodada integral v0.12 → 1.0)

> **Documento de retomada (HANDOFF).** Único estado durável da rodada; não há segundo arquivo de estado. Quem continuar: `git fetch origin`, partir de `main` (a branch da rodada foi integrada e apagada), conferir `git status` limpo, ler a "Fila" e retomar o primeiro item `pronto`. Não repetir CP aceito. Evidência bruta (logs, julgamentos, relatórios com caminhos locais) fica fora do Git, em `../v012-integral-evidence/` ao lado do checkout; aqui entram só agregados.

## Identidade da rodada

| Item | Valor |
|---|---|
| Missão | integral v0.12 → v0.13 → v0.14 → prontidão 1.0 (ordem do mantenedor, 19/12/2026) |
| Base | `6641330` (PR #7, 0.12.0rc1); `main` `ac3b74e` |
| Branch | `evolution/integral-voznativa-v1`: integrada em `main` pela PR #9 (`de49773`) e apagada em 20/12/2026 |
| Host | Claude Code 2.1.317, VS Code, Windows 10, Python 3.12.6 |
| Worktree limpa da base | `../v012-integral-base` (detached `16a1d69`), só leitura durante a suíte |
| Efeitos externos | rodada integrada em `main` (PR #9, `de49773`), tag `v0.13.0rc1` e pre-release (ver I-13); branches da rodada apagadas; Assertiva PR #25 com merge (ver I-12). Antes disso: #7 e #8 fechadas sem merge em 20/12/2026, absorvidas pela #9 (autorização do mantenedor); 15 branches remotas já contidas em `main` apagadas na mesma data, e as 3 restantes, contidas na #9, logo depois (tags intactas; no remoto ficam `main` e a da rodada); 24 chamadas de juiz pela assinatura (`claude -p`, haiku), sem custo extra; nenhuma tag, release, CI remoto ou merge |

## Checkpoints

| CP | Estado | Commit | Evidência |
|---|---|---|---|
| CP0 reconciliação, baseline | concluído | `16a1d69`, `7b1a279` | [`PLAN.md`](PLAN.md); baseline em [`AUDIT.md`](AUDIT.md) |
| CP1 VN-B seleção | concluído (FIXED) | `85e4a0e` | `evals/test_v013_candidate_selection.py` |
| CP1 VN-C juiz preguiçoso | concluído (FIXED; sonda live 24 chamadas) | `8f26c90` | `evals/test_v013_judge_inventory.py` |
| CP1 VN-A inventário | concluído (MANTIDO) | — | [`AUDIT.md`](AUDIT.md) |
| CP2 V105-GAP-23 | concluído (EXPLAINED) | — | [`AUDIT.md`](AUDIT.md) |
| CP3 leitura de outras partes do DOCX | concluído (TESTED_LOCAL; Word real n=1) | `0eec64e` | `evals/test_v013_docx_other_parts.py` |
| CP11 R9 na candidata + determinismo | concluído | `13f852b` | [`AUDIT.md`](AUDIT.md) |
| CP1' segunda passagem da auditoria (oráculo, VN-B, VN-C, DOCX) | concluído | `d9e09fa`, `c3450e3`, `ebd25f5` | [`AUDIT.md`](AUDIT.md) "Segunda passagem" |
| CP2.4 ordem temporal e conteúdo trocado | concluído (QUALIFIED pelo juiz; sem regra lexical) | `3ca3c1d` | `scripts/v013_judge_qualification.py`; [`AUDIT.md`](AUDIT.md) |

Suíte na candidata (árvore de trabalho igual a `13f852b`): 1.586 testes, 1.583 aprovados, 3 pulados, 0 falhas; gates locais congelados PASS. Mutação dirigida dos guards novos: 6/6 mortos. Segunda passagem (árvore igual a `3ca3c1d`): 1.605 testes, 1.602 aprovados, 3 pulados, 0 falhas; mutação dirigida de 3 guards novos: 3 mortos, depois de um sobrevivente (entrega da candidata retida) revelar um teste fraco, reforçado.

## Fila (por prioridade)

Estados: READY, RUNNING, DONE, PARTIAL, BLOCKED, NOT_RUN, DEFERRED. Mandatos: prompt integral v0.12–v1.0 e mandato de continuidade (19/12/2026); IDs VN-L/VN-E nos registros de `docs/research/` e da v0.11/v0.12.

| ID | Capacidade (CP do prompt) | Estado | Próxima ação / aceite |
|---|---|---|---|
| I-01 | auditoria retroativa da 1ª janela: oráculo, VN-B, VN-C, DOCX (CP1; VN-L10/L11) | DONE `d9e09fa` `c3450e3` `ebd25f5` | — |
| I-02 | ordem temporal, conteúdo trocado, papéis (CP2.4; VN-L07) | DONE `3ca3c1d` (juiz qualificado: 0/44 falso aceite; sem regra lexical) | reabrir com falso aceite de um juiz em uso |
| I-03 | qualificação do juiz como instrumento (CP10) | DONE: haiku e Codex 0/44 falso aceite; Codex 31/34 legítimas; técnico 0/26 | `--relation` agora obrigatório (erro de método desta janela, ver AUDIT) |
| I-04 | V011-GAP-34 contrato único de condensação (CP2.2) | DONE `INCONCLUSIVE` (juiz abaixo do piso nas âncoras fiéis; 2 de 3 âncoras erradas por autoria); produto inalterado | nova tentativa só com fatos atômicos e âncoras auditadas antes do congelamento |
| I-05 | Observatory com v0.11/v0.12/candidata (CP9; VN-L31) | DONE `aa1ec94` (seção 11: R9 por versão, cartões por protocolo, gates da 1.0; QA no Edge PASS) | atualizar o cartão GAP-34 e o I-03 quando rodarem (`history`, `observatory_campaigns.json`) |
| I-06 | templates, texto acadêmico e científico (CP4; VN-L21–L23) | PARTIAL: pares técnicos, unidade por extenso. Hedge retirado em texto real medido com plano congelado (`5f202df`): 100/100 nas discussões do SciELO, 159/160 nos 427 textos, todos por `modality_changed` (dívida VN-A paga). Ano de citação com letra ("1992a") FIXED. ABNT: catálogo oficial ainda não lido (página por script); nada registrado — [`AUDIT.md`](AUDIT.md) | normas ABNT por uma pessoa num navegador; edições propostas pelo planner em discussões (37/120) sem juízo de qualidade |
| I-07 | corpus real ampliado e governança (CP5; VN-L17–L19) | PARTIAL `5686568`: 8 autores literários em domínio público (registro, política `public-domain`, R9 593/598). Jornalismo: 120 notícias do Wikinotícias (CC BY 4.0; Agência Brasil conferida e excluída, sem licença), R9 557/557 com o código congelado; falso positivo "são São Paulo" corrigido — [`AUDIT.md`](AUDIT.md) Ciência: 120 discussões do SciELO Brasil (CC BY conferida por artigo), R9 644/644 depois da correção do ano com letra | divulgação científica para leigos, regiões; conferir as notícias item a item antes de enviá-las a modelo externo; obras novas ainda não usadas como teste |
| I-08 | atlas regional, histórico, cultural (CP6; VN-L12–L15) | PARTIAL `3109ca3`: texto de época/literário não é editado pela norma de hoje sem pedido; ortografia antiga já preservada | regional: fontes com falantes (ALiB, VARSUL) ainda só catalogadas; packs seguem DRAFT/E0 |
| I-09 | Voice Profile v3 (CP7; VN-L20) | DONE: não adotado, v2 mantido; drift medido (gênero bem, autor pouco) | v3 só com autor consentido e perfil por gênero/canal |
| I-10 | integração, hosts, instalação, UX (CP9; VN-L02/L33) | PARTIAL: Skill no host real medida na Q03 da v0.12; pacote pelo `qualify` (I-12) | jornada nova só com pergunta nova |
| I-11 | campanha comparativa (CP10; VN-L27) | BLOCKED: o protocolo do Q03 (v0.12) exige juiz cego de outro fornecedor, e o braço Codex foi encerrado pelo mantenedor nesta rodada; o protocolo não é trocado por um mais fácil | juiz de outro fornecedor disponível |
| I-15 | juiz em texto real: violações que o gate deixa chegar ao juiz (ação 1 do Framework) | DONE (`5a83914` plano): haiku 2/61 falso aceite (1/61 com releitura justificada), 16/16 controles; Codex parcial 14/14 (limite de uso; braço encerrado pelo mantenedor) — [`AUDIT.md`](AUDIT.md) | omissão em texto longo de diálogo: ponto cego comum ao gate e ao haiku; nenhuma mudança sem medida própria |
| I-16 | entregas da Skill sem `compare` (ação 2 do Framework) | DONE: 35 de 53 entregas editadas sem `compare` (66%); 18 de 18 edições em tarefas de não mudar, sem `compare`; só 8 no texto final — [`AUDIT.md`](AUDIT.md) | — |
| I-17 | mecanismo no host que exija `compare` antes de entregar texto editado | DONE `NOT_ADOPTED` (`cb86dfa` plano): 48 sessões, dano 0 nos dois braços; o hook fez o agente recuar em 3 de 3 reduções pedidas numa repetição — [`AUDIT.md`](AUDIT.md). Achado do piloto: hora por extenso × algarismos, corrigido (`389bcc1`) | — |
| I-12 | dogfoods Assertiva/Derivanta, qualificação final (CP11) | PARTIAL: dogfoods DONE ([`DOGFOOD.md`](DOGFOOD.md)): Engine `COMPARABLE` 273/20/1, triado; Assertiva suíte nativa PASS (2.318) e wheel PASS, testes contra o wheel NOT_RUN (só pytest no estágio de artefato); Framework (sessão real, Skill ativada) 5 ações; VozNativa → Assertiva 888 frases, 0 diagnósticos. Achado comum a Engine e Framework: fila da v0.13 fora de `EVIDENCE_PATHS`, corrigido. `qualify --scope release --offline` em `70aed90`: INCOMPLETE (exit 3; pty, CI, holdout, humano) | retorno às ferramentas: Engine #11–#12 abertas. Segunda rodada (20/12/2026): a Skill da Assertiva auditou o VozNativa numa sessão real; a Skill instalada tinha 7 referências quebradas, corrigido (`3c3fb88`). Na Assertiva, #21 e #22 corrigidas na [PR #25](https://github.com/Soturine/Assertiva/pull/25), com merge em `main` (`92f52b9`, 20/12/2026, autorizado pelo mantenedor) depois de resolver o conflito com a #26; #21 e #22 fechadas; #23 fechada (já corrigida na `main`; a 1ª rodada testou a revisão antiga `2618d95`) — [`DOGFOOD.md`](DOGFOOD.md) |
| I-18 | diagnóstico em erros injetados (VN-L05/L06/L09; V011-GAP-14 "nós entra", lista fechada por decisão A-06) | DONE: plano congelado em `b505fee`; `plural_agreement` decide pela classe da palavra seguinte. Sinais em texto publicado 90 → 30 (desenvolvimento), 6 → 5 e 11 → 2 (conferência); recall de plural igual na conferência. Desvio da regra congelada registrado no AUDIT. "Nós" segue pela lista fechada | regra geral de "nós"; verbo após clítico (limite) |
| I-19 | dívidas de leitura: "uma hora e meia", "às duas e meia", `features` sem caixa ("RS") (v0.11, dívidas técnicas) | DONE: as três corrigidas, com teste vermelho por caso. O R9 pegou um falso alarme da 1ª versão ("ainda uma" lido como "da uma"), corrigido. Literário 595/598, notícias 557/557, 427 textos 1.627/1.632 | — |
| I-20 | roteador em jornalismo (VN-L04; V105-GAP-18 `ACCEPTED_RISK`): `unknown` em 97 de 120 notícias | NOT_ADOPTED (medido): declarar `news` nas 97 não muda nenhum plano e só acrescenta 3 diagnósticos de baixa gravidade (2 `tense_switch` ambíguos, 1 `ter_existential` de estilo). Reconhecer o gênero não mudaria o que o agente faz; o risco aceito continua aceito — [`AUDIT.md`](AUDIT.md) | reabrir se o planner passar a depender do gênero |
| I-21 | entidade derivada em condensação (V011-GAP-26) | PROPOSED | exige saídas de modelo em condensação pedida sobre textos novos |
| I-22 | Skill em outros hosts (VN-E06/VN-L02; V105-GAP-01) | BLOCKED | Codex: limite de uso e braço encerrado pelo mantenedor; Gemini CLI não instalado |
| I-13 | CI remoto final, merge, tag, release (CP12) | DONE: CI final [#136](https://github.com/Soturine/VozNativa/actions/runs/50636928552) em `b372ad7`, 8/8; PR #9 em `main` (`de49773`). Versão `0.13.0rc1` na PR #10, CI [#137](https://github.com/Soturine/VozNativa/actions/runs/50638267629) em `ad38224`, 8/8, merge `8b7a396`. Tag anotada `v0.13.0rc1` e [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.13.0rc1) em 20/12/2026, autorizados pelo mantenedor; Latest continua `v0.10.0`; fora do PyPI. Branches da rodada apagadas | estável: Q05, revisão humana cega, holdout independente (I-14) |
| I-14 | Q05, revisão humana cega, holdout independente | BLOCKED | mantenedor; pessoas reais |

Backlog consolidado em 20/12/2026, a pedido do mantenedor. Lidos os itens abertos das matrizes da v0.11 (VN-E01–E10, VN-L01–L35, gaps V011/V105), da v0.12 e desta rodada. O que avançou na v0.12/v0.13 ficou nos itens acima: Observatory (I-05), dogfood (I-12), literatura e corpus (I-07), Voice Profile (I-09), GAP-34 (I-04), GAP-23 (CP2). O que depende de pessoas, de corpus consentido ou de autorização continua em I-13/I-14: VN-L12–L15, L17–L20, L27/L28, Q05 e CI. O que pode ser feito agora entrou como I-18 a I-22.

## Evidência fora do Git

`../v012-integral-evidence/`: `qualify-*.json`, `vnc/` e `vnc2/` (pares, sondas live, replay, `judge-haiku-v013.jsonl` e resumo), `r9-*.json`, `privacy-*.json`, `mutate.py`, `v012-round-raw/` (cópia dos registros brutos da v0.12, antes só numa pasta temporária: Q03, conferência no Word, R9).

Em 19/12/2026, entre 16h40 e 17h53, uma limpeza de disco do mantenedor removeu essa pasta inteira, junto com `../v0105-work` (evidência bruta da v0.10.5). Ficaram os agregados, planos, manifestos e scripts commitados. O que é determinístico (R9, pares do I-15 pela semente) pode ser regerado; as respostas de modelos (juízes, sessões da Skill, sessão do Framework) não voltam sem chamadas novas. A evidência posterior a essa hora está na mesma pasta, recriada.

## Bloqueios que dependem de terceiros

- Q05 (exposição histórica, V011-GAP-28): decisão do mantenedor; nenhuma reescrita de histórico.
- Revisão humana cega, holdout independente, falantes/especialistas regionais, corpus de voz consentido: pessoas reais.
- CI remoto final, merge, tag, release: autorização específica.

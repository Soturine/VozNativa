# Plano da v0.12.0 — Adaptive Editorial Intelligence & Native Document Intelligence

> VN12-CP0, 14/12/2026, **antes de qualquer mudança de comportamento** desta rodada. Escopo, orçamento, regra de parada e critérios ficam congelados aqui: podem ganhar gates, nunca perder piso. Os critérios Q01–Q13 da v0.11 ([`../v0.11/PLAN.md`](../v0.11/PLAN.md)) e R1–R18 da v0.10.5 continuam congelados e não são editados; os CPs desta rodada chamam-se VN12-CPn e não substituem CP0–CP15 da v0.11.

## Base reconciliada (conferida ao vivo em 14/12/2026)

| Referência | Estado |
|---|---|
| `main` = `dev/v0.11.0` | `ac3b74e`, tag e pré-release `v0.11.0rc1` (08/12); última estável `v0.10.0`; CI 48119517278 8/8 em `b30fa06` (os dois commits seguintes são só documentação) |
| PRs e issues abertas no VozNativa | nenhuma (`gh pr list`, `gh issue list`) |
| Branch de trabalho | `dev/v0.12.0`, criada de `origin/main` (`ac3b74e`) |
| Identidade Git | `Rafael Souza <64234795+Soturine@users.noreply.github.com>` (local), sem trailers |
| Hosts e ferramentas nesta máquina | Claude Code 2.1.317; Python 3.12.6; Word 16 por COM (render real possível); pypdf 6.15.0; python-docx 1.2.0 (instalado, **não** é dependência do produto). Ausentes: Codex CLI (só a pasta de configuração), Gemini, modelo local, macOS, distro Linux no WSL (só `docker-desktop`): o pty Ubuntu só roda no CI |
| Corpus real local | `~/.voznativa/fire-trial/items.jsonl` (427 itens da v0.10.5, fora do checkout; só ids e medidas saem da máquina) |
| Saídas reais da v0.11 (277) | **não estão nesta máquina**: replays que dependem delas ficam NOT_RUN |

### Inventário de branches (ahead/behind contra `main`, por SHA)

Igual à tabela do prompt da rodada: `docs/adaptive-assurance-research-20261207` (`23e12f3`) é o único remoto com commit exclusivo (1/91); os demais são ancestrais da `main` (integrados ou históricos). Nenhuma branch ou tag é apagada; nenhum histórico é reescrito.

**Divergência local encontrada:** a `dev/v0.10.5` **local** tem 3 commits nunca publicados (`038a2ba`, `0259dab`, `869f0c7`, 20/11), ausentes da `main`, da 0.10.5 integrada e da rc1.

### Intake (decisões)

| Origem | Decisão | Motivo |
|---|---|---|
| `23e12f3` (`docs/ADAPTIVE_ASSURANCE_RESEARCH_20261207.md`) | **cherry-pick** (`-x`, autoria preservada) | arquivo novo, sem conflito; é proposta datada (PROPOSED/NOT_RUN): não vira política na SKILL nem substitui a METHODOLOGY; seus IDs VO-01–05 entram na rastreabilidade. Branch original preservada; nenhum PR separado |
| `038a2ba` (DOCX: parágrafo editado não ganha formatação) | **cherry-pick só de código e teste** | correção real ausente da `main`; vermelho em `ac3b74e` (1 falha), verde depois. As notas históricas da v0.10.5 que o commit editava não são tocadas |
| `0259dab` (privacy gate com localização; caminhos do relatório de integração) | **intake seletivo** | a parte do relatório (caminho do arquivo de casos e linha de versão sem caminho absoluto fora do checkout) entrou com teste vermelho antes; a reescrita do gate conflita com o gate da v0.11 (base64, ids pessoais, relato só por contagem) e traz uma faixa de caracteres corrompida pela codificação: **backlog** (localizar achados sem ecoar o valor) |
| `869f0c7` (docs da v0.10.5 e saneamento de 5 relatórios) | **não integrado** | superado pelo saneamento rastreável da v0.11 (`a9c31d1`, V011-GAP-28); editar a qualificação histórica da v0.10.5 reescreveria resultado antigo |

### Discrepâncias reconciliadas no CP0

| Item | Verificação | Correção (sem apagar histórico) |
|---|---|---|
| V011-GAP-36 FIXED no GAP_REGISTER; METHODOLOGY o dá como exemplo ativo | `markers_pt_br.json` em `ac3b74e`: `review_only_on_addition` só tem `causality.causal`; `c9b729c` reverteu a mudança para manter `mod-006` | estado ativo vira **OPEN (revertido em `c9b729c`)**, com o experimento e a reversão preservados; o exemplo da METHODOLOGY passa a dizer que a simplificação foi medida e revertida |
| Q01: matriz por linha não atualizada | `TRACEABILITY.md` da v0.11 tem estados do CP0 | a matriz desta rodada (`TRACEABILITY.md` desta pasta) dá o estado atual de cada ID; a da v0.11 fica como histórico |
| Q11: "Assertiva (estático)" × dogfood com `audit --execute` | `EXECUTION_STATE` v0.11 (CP11: "estático e com execução"), issue Assertiva#18 | `audit --execute` **rodou** numa revisão intermediária da v0.11; **não** rodou na revisão final; errata registrada na qualificação da v0.11 |
| Q12: 8.800 palavras | critério congelado é 17.600 (1,02×); 8.800 é 1,17×, fora do critério | os dois números são relatados; só o de 17.600 decide |

## Escopo congelado

| Pacote | Prioridade | Nesta rodada | Fora (backlog com destino) |
|---|---|---|---|
| VN12-01 integração e rastreabilidade | P0 | este plano; matriz por ID com estado atual; errata da v0.11 | reauditoria integral (não se refaz: incremental nas unidades alteradas) |
| VN12-02 qualidade editorial | P0 | V011-GAP-36 (hipótese única abaixo); V011-GAP-34 só com status fiel (sem nova campanha: não há juiz de outro fornecedor nem conjunto novo); Q04 medido no corpus real local pelo protocolo R9 | novas listas, taxonomias de negação/homógrafos, GAP-14, GAP-26, `numerals` |
| VN12-03 leitura native-first | P0 | relatório de cobertura do DOCX (partes lidas e não lidas, elementos detectados) e do PDF (páginas sem texto, imagens, limites); detecção de pacote inseguro (macro, assinatura, criptografia, relação externa, bomba de descompressão); erro acionável | OCR, Docling, leitura de cabeçalho/rodapé/nota para edição |
| VN12-04 DOCX seguro | P0 | escrita atômica com releitura do arquivo efetivo e checagem antes de entregar; falha injetada sem artefato final nem temporário; render e reabertura no Word real (COM) como qualificação; comentários e revisões preexistentes preservados | Track Changes nativo (não implementado; nada anunciado), edição de PDF, ODT/PPTX/LaTeX |
| VN12-05 qualificação e UX | P0 | suíte, `qualify --offline`, pacote limpo, privacidade, SKILL simplificada sem perder contrato, docs; uma sessão real da Skill instalada no Claude Code (host) | Codex/Gemini/modelo local (ausentes: NOT_RUN) |
| VN12-06/07/08 | P1 | **não entram**, salvo sobra clara de orçamento depois do P0: templates/ciência, voz (Q07), Observatory ficam DEFERRED com destino | — |

## Orçamento e regra de parada (congelados)

- **Chamadas de modelo:** teto de **US$ 2** em preço equivalente informado pelo `claude` CLI (login da conta, sem chave), para no máximo uma sessão real de host (ativação e fluxo da Skill instalada) e uma checagem live final. Nenhum serviço pago novo, nenhum detector, nenhum envio de material privado ou do corpus real a modelo.
- **Q03 (campanha B0/B3/B4/B5 × 3 repetições, juiz cego de outro fornecedor): NOT_RUN.** O juiz de outro fornecedor não está disponível nesta máquina; o protocolo não é trocado por um mais fácil e Q03 não vira PASS.
- **Investigação comparativa:** no máximo uma por problema material (GAP-36), com controles; resultado desfavorável encerra a hipótese.
- **Segunda rodada** só para regressão bloqueante comprovada, infraestrutura inválida ou segurança, com motivo registrado.
- **CI remoto:** uma execução `workflow_dispatch` final, só com autorização; sem autorização, a entrega é a branch e o PR.
- Pendência que depende de pessoa, Word ausente ou host ausente vira BLOCKED/NOT_RUN e o trabalho local continua.

## Hipótese única para V011-GAP-36 (definida antes de medir)

O falso bloqueio de P21 é uma **substituição** (uma palavra da fonte trocada, na mesma posição, exatamente pelo marcador modal); `mod-006` e os controles do teste herdado são **inserções** (nenhuma palavra da fonte ocupava o lugar). Hipótese: um acréscimo de marcador modal que só substitui uma palavra da fonte vira pergunta (`major`, `review_required` sem juiz, nunca aceitação); inserção continua `critical`; retirada continua `critical`. Sem lista, sem limiar de distância, sem caso específico.

**Critério de adoção:** nenhum caso congelado muda (semântico dev, holdouts, eventos, predicados, regressão de decisão do `qualify`); `mod-006` continua `fail`; os três controles de inserção e os três de retirada do teste herdado continuam `fail`; P21 sai de `fail` para `review_required`; controles novos contrastantes (substituição de palavra comum por modal → nunca verde). Se qualquer piso cair, a hipótese é rejeitada e GAP-36 fica OPEN com o limite documentado.

## Critérios desta rodada

Herdados sem alteração: Q01–Q13 e a regra de decisão da v0.11. Acrescidos (documentos e compatibilidade):

| # | Condição verificável | Piso |
|---|---|---|
| D1 | Original intocado | sha256 do arquivo de origem idêntico antes e depois de toda operação (`extract`, `apply`, `rewrite --docx-out`, `pdf annotate`, falha injetada) |
| D2 | Cópia DOCX efetiva | o arquivo gravado é **relido** e checado antes de ser entregue; parágrafos não editados, partes e XML fora dos parágrafos idênticos; abre no Word real sem reparo (observado por COM) ou `NOT_RUN` explícito |
| D3 | Falha e retomada | falha injetada na escrita não deixa arquivo final nem temporário; repetir a operação produz o mesmo resultado |
| D4 | Cobertura honesta | a extração diz o que leu e o que não leu (por parte e por tipo de elemento) e nunca afirma leitura completa quando há texto fora do alcance |
| D5 | Pacote inseguro | macro, assinatura digital, criptografia/senha, relação externa, DTD e bomba de descompressão são detectados; edição recusada ou sinalizada com motivo; nenhuma rede |
| D6 | Compatibilidade | comandos, códigos de saída e formatos JSON existentes continuam (campos só acrescentados); suíte herdada verde |

**Regra de decisão (congelada):** estável só se a regra da v0.11 for satisfeita (Q03 NOT_RUN já a impede nesta rodada) **e** D1–D6 PASS. Caso contrário, `0.12.0rc1` ou PR não publicado, com o motivo. Merge, tag e release dependem de autorização explícita do mantenedor nesta rodada; PyPI não está autorizado.

## Riscos

- Mudança no gate (GAP-36) altera status de saídas reais que não estão nesta máquina: medido só nas suítes congeladas e no corpus local; o replay das 277 saídas fica NOT_RUN.
- Word por COM pode exibir diálogo e travar: roda com alertas desligados, tempo limite e arquivo sintético.
- Python 3.12 local; 3.11/3.13 e Ubuntu só no CI final.

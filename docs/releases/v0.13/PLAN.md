# Plano da rodada integral (v0.12 RC → v0.13 → prontidão para a 1.0)

> CP0, 19/12/2026, **antes de qualquer mudança de comportamento** desta rodada. Ordem de trabalho do mantenedor: missão integral v0.12–v1.0 (arquivo fora do repositório). Critérios ficam congelados aqui: podem ganhar gates, nunca perder piso. Q01–Q13 (v0.11), D1–D6 (v0.12) e R1–R18 (v0.10.5) continuam congelados e não são editados. Estado de execução e retomada: [`EXECUTION_STATE.md`](EXECUTION_STATE.md); estado por ID: [`TRACEABILITY.md`](TRACEABILITY.md).

## Base reconciliada (conferida ao vivo em 19/12/2026)

| Referência | Estado |
|---|---|
| `main` = `dev/v0.11.0` | `ac3b74e` (0.11.0rc1, pré-release); última estável publicada `v0.10.0` |
| PR #7 | `dev/v0.12.0` @ `6641330`, aberto, sem reviews nem comentários; 14 commits à frente da `main`, 0 atrás; CI 49217943825 8/8 em `102b94e` (`5f3ec8e` e `6641330` só evidência, conferido por `git diff --name-only`) |
| PR #8 | `docs/adaptive-methodology-review-20261215` @ `7c7f6d7`, draft, só `docs/evaluation/METHODOLOGY.md` (+89 linhas), sem reviews |
| Issues abertas | nenhuma |
| Branches remotas | 19, iguais ao snapshot do prompt (SHAs conferidos com `git ls-remote`) |
| Branch de integração | `evolution/integral-voznativa-v1`, criada de `6641330`; #8 integrada por merge `--no-ff` (`16a1d69`), autoria preservada, sem conflito textual |
| `dev/v0.10.5` local | 3 commits não publicados (`038a2ba`, `0259dab`, `869f0c7`); já decididos no CP0 da v0.12 (código DOCX absorvido, intake seletivo de privacidade, saneamento superado); não se repete o intake |
| Host | Claude Code 2.1.317 (VS Code); Python 3.12.6; Windows 10; identidade Git local `Rafael Souza <64234795+Soturine@users.noreply.github.com>`, sem trailers |
| `/goal` | o comando foi chamado sem condição ("No goal set"); a missão segue pelo estado durável deste diretório, sem controlador concorrente |

### Intake (decisões)

| Origem | Decisão | Motivo |
|---|---|---|
| PR #7 (`6641330`) | **INTEGRATED** (base da candidata) | RC original preservada; a branch e o PR não são alterados |
| PR #8 (`7c7f6d7`) | **INTEGRATED** por merge, com reconciliação semântica | a seção 3 da METHODOLOGY dizia que a simplificação do GAP-36 "não está ativa": a #7 adotou outra hipótese (substituição no lugar, `94ce643`); o texto ganha a nota datada sem apagar a lição. VN-A/B/C viram hipóteses com critério nesta rodada (abaixo) |
| `23e12f3` | **EQUIVALENT** | já cherry-picked com `-x` na #7 (arquivo `docs/ADAPTIVE_ASSURANCE_RESEARCH_20261207.md` idêntico); não se repete |
| demais branches remotas | históricas (0 à frente da `main`) | nada a integrar; nenhuma é apagada |

## Hipóteses VN-A/B/C (fixadas antes de medir)

**VN-C — juiz que inventaria só a afirmação fácil.** Reprodução estática no código da #7: tirar a exceção ou a condição de uma frase ("exceto se houver greve", "desde que o cliente confirme") dá só alertas `major` (`condition_changed`, `possible_omission`), porque a mesma contagem de marcador cai numa paráfrase legítima ("salvo em caso de greve"): promover a `critical` criaria falso bloqueio (VN-A). Esses alertas vão ao juiz como perguntas; se ele responde `acceptable` a cada um, com razão, e lista só o prazo e o valor, `validate` e `_resolve_alerts` aceitam.
Hipótese: uma resposta `acceptable` a um alerta cuja evidência aponta um trecho do original **ausente** da candidata (a oração perdida de `possible_omission`; o marcador retirado de um alerta cuja contagem caiu) só vale se alguma afirmação do inventário do juiz tratar desse trecho. Sem isso, o alerta fica sem resposta válida: `review_required`, nunca `fail`, nunca aceito. Sem lista de palavras: o trecho vem do próprio alerta.
Critério de adoção: (1) nenhum caso congelado muda (`semantic:dev`, holdouts, `decision:regression`, `router:regression`); (2) controle estático com juiz preguiçoso nos 6 pares de violação: 0 aceitos (hoje: aceitos); (3) juiz diligente (inventário cobre o trecho) nos pares legítimos continua aceito; (4) sonda live com juiz real (haiku, 2 repetições, pares de desenvolvimento escritos pelo agente, **não** holdout): o custo (pares legítimos aceitos hoje que passariam a `review_required`) é relatado e não passa de 2 em 12 julgamentos. Se qualquer item falhar, a hipótese é rejeitada e o limite fica documentado.

**VN-B — seleção lexicográfica.** O ranking (status, número de `major`, fórmulas fortes, edições fora do plano) só escolhe entre candidatas da mesma tentativa; com o padrão `candidates = 1` ele nunca escolhe. Hipótese a verificar: com `candidates > 1`, quando o juiz rejeita a escolhida, as outras candidatas elegíveis da mesma tentativa são descartadas e o engine gera de novo. Critério: reproduzir com provider estático; só mudar se a alternativa (julgar a próxima elegível antes de gerar de novo) reduzir `returned_original` sem aceitar candidata reprovada e sem chamada de geração a mais. Caso contrário, manter e registrar.

**VN-A — falso bloqueio antes do juiz.** Inventário dos produtores de `critical` (código, evidência, autoridade, destino) na candidata. Nenhuma severidade é mudada sem um falso bloqueio reproduzido em texto real e controles que mantenham a violação comprovada de condição, número, agente ou atribuição.

## Escopo e prioridade (esta janela)

| Pacote | Prioridade | Entrega verificável | Fora (destino) |
|---|---|---|---|
| I0 integração, matriz, estado | P0 | este plano; `TRACEABILITY.md` cumulativa; `EXECUTION_STATE.md` | — |
| CP1 VN-A/B/C | P0 | hipóteses acima, com evidência e decisão | auditoria integral linha a linha (incremental) |
| CP2 qualidade editorial | P1 | motivo por tentativa e conservadorismo do engine (V105-GAP-23) sobre os registros existentes; GAP-34 com estado fiel | nova campanha de condensação (precisa conjunto novo e juiz de outro fornecedor) |
| CP3 documentos | P1 | leitura (não edição) do texto de cabeçalho, rodapé, notas e comentários do DOCX com cobertura honesta | OCR, Track Changes nativo, PDF visual |
| CP9 Observatory | P1 | dados da v0.11/v0.12 com histórico marcado, sem agregar braços incompatíveis | Context Studio novo |
| CP11 qualificação | P0 | suíte, `qualify --scope release --offline`, pacote, privacidade, por SHA | CI remoto (só com autorização, uma rodada final) |
| CP4–CP8, CP10 | P2/P3 | registro de destino, pesquisa e limites | campanhas live grandes, corpus novo, humanos (dependem de pessoas e orçamento) |

## Orçamento e regra de parada (congelados)

- Chamadas de modelo só pela assinatura (`claude -p`, login da conta); nenhuma API paga, nenhum crédito, nenhum serviço novo. Nenhum texto privado ou do corpus real vai a modelo; as sondas usam pares fictícios escritos pelo agente.
- Uma investigação comparativa por hipótese; resultado desfavorável encerra a hipótese.
- CI remoto: no máximo uma execução final, com autorização explícita; sem ela, a entrega é a branch e o PR.
- Push só da branch de integração, depois do gate de privacidade e da suíte; nunca `main`, tag ou release sem autorização específica.

## Regra de decisão (congelada)

Estável só se a regra da v0.11 for satisfeita (Q05 decidido pelo mantenedor, revisão humana cega e holdout independente reais) **e** D1–D6 PASS **e** os gates 1–9 da 1.0 do ROADMAP tiverem a evidência mínima. Caso contrário: release candidate ou branch não publicada, com o motivo. Nesta rodada, Q05 e os humanos dependem de terceiros: a 1.0 estável **não** é declarável.

## GAP-34: experimento A/B do redator (pré-registro, fixado antes de qualquer execução)

**Hipótese.** O redator recebe, num pedido de resumo, só "preservar" frase a frase; o juiz aplica o contrato de condensação (deixar de fora o que o pedido não precisa; o que fica não muda). Um bloco no prompt do redator só com "o que fica não muda" e licença para **deixar de fora**, sem licença para generalizar ou arredondar (a variante com essa licença foi rejeitada na v0.11, A-33), reduz erros críticos de fidelidade sem piorar o atendimento ao limite nem induzir cortes em pedidos que não pedem corte.

**Conjunto.** `evals/v013/condensation_tasks.json`: 8 condensações com limite de palavras e 2 controles "sem cortar", textos inventados em domínios diferentes dos da v0.11, fatos anotados antes (`must`: o propósito do pedido precisa; `may`: pode sair, mas se fica não muda). Desenvolvimento interno, não holdout.

**Braços.** A: prompt do produto hoje (`rewrite-prompt --mode ADAPT --attr pedido=...`). B: o mesmo com o bloco de `scripts/experiments/v013_condensation_ab.py`. Redator haiku (`claude -p`), 3 repetições, células intercaladas em ordem aleatória com semente fixa. Juiz: `codex exec` (outro fornecedor), cego ao braço, ordem aleatória, classifica cada fato (`kept_same`, `kept_changed`, `omitted`) e lista acréscimos; a criticidade é calculada pela anotação, não pelo juiz.

**Crítico** = algum fato `kept_changed`, ou um `must` omitido, ou acréscimo sem suporte. Limite de palavras contado à parte (determinístico).

**Qualificação do juiz (antes de ler os braços).** Âncoras fiéis e quebradas por tarefa de condensação: o juiz precisa pegar ≥ 7 de 8 quebradas e deixar limpas ≥ 6 de 8 fiéis; mais de 10% de respostas inválidas em qualquer etapa também torna o resultado `INCONCLUSIVE`.

**Regra de decisão** (24 condensações e 6 controles por braço):
- **ADOPT B** se críticos(B) ≤ críticos(A) − 3, e `must` omitidos(B) ≤ (A) + 2, e acima do limite(B) ≤ (A) + 2, e omissões nos controles(B) ≤ (A);
- **REJECT** se críticos(B) ≥ críticos(A) + 2 ou omissões nos controles(B) > (A) + 1;
- senão **NO_MEASURABLE_GAIN** (fica A, registrado). Sem nova rodada por resultado desfavorável; o conjunto vira desenvolvimento depois de lido.

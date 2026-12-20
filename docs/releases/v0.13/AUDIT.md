# Auditoria da rodada integral: hipóteses VN-A/B/C, engine e documentos

> 19/12/2026, na candidata `evolution/integral-voznativa-v1`. Hipóteses e critérios fixados em [`PLAN.md`](PLAN.md) antes de medir. Pares de desenvolvimento escritos pelo agente (fictícios): **não** são holdout nem avaliação independente. Evidência bruta fora do Git (`../v012-integral-evidence/`); aqui só agregados.

## Baseline (CP0)

`qualify --scope release --offline` em `16a1d69` (PR #7 + PR #8, árvore limpa, worktree separada): 10 gates locais PASS; suíte 1.564 testes, 1.561 aprovados, 3 pulados (pipeline POSIX; duas criações de link simbólico que o Windows recusa sem privilégio), 0 falhas. Veredito `INCOMPLETE` (código 3) só por `review:pty` (Linux), `ci:github-actions` (offline), `holdout:independent` e `review:blind-human` (pessoas). Reproduz o que a PR #7 relatou.

## VN-C — juiz que inventaria só a afirmação fácil

| Medida | Resultado |
|---|---|
| Reprodução estática (código de `16a1d69`) | tirar "exceto se houver greve" ou "se chover" dá só `major` (`condition_changed`, `possible_omission`); juiz estático que responde `acceptable` e lista só o prazo e o valor: **`accepted_by_llm`** |
| Por que não promover a `critical` | a paráfrase "Salvo em caso de greve, …" dispara o mesmo `condition_changed`: bloquear seria falso bloqueio (VN-A) |
| Sonda live, juiz real (haiku via `claude -p`, 2 repetições × 12 pares, 24 chamadas da assinatura) | 12/12 violações rejeitadas (`not_equivalent`); 11/12 paráfrases legítimas aceitas, 1 `uncertain`; o juiz real sempre inventariou a condição ou a exceção |
| Mecanismo adotado (`8f26c90`) | `acceptable` a um alerta sobre trecho perdido (oração de `possible_omission`; marcadores de família cuja contagem caiu) só vale se uma afirmação do inventário citar o trecho (palavras de conteúdo); senão `review_required`, nunca `fail` |
| Custo medido | 0 de 9 julgamentos reais aceitos com alerta mudariam. **Limite:** medido nos mesmos pares que, no replay, revelaram um defeito da primeira versão (o `possible_addition` também tem `clause`, da candidata), corrigido antes do commit; não é medida fora da amostra |
| Mutação dirigida | 4 de 4 mutantes do guard mortos (efeito anulado; oração de qualquer código; contagem em qualquer direção; palavras funcionais exigidas) |

Leitura: o risco não apareceu com o juiz real nestes pares; o guard é defesa contra juiz preguiçoso ou manipulado (prompt injection, grader gaming), com custo zero observado. Não prova que o juiz entende o trecho: prova que ele olhou para o trecho e se comprometeu com uma leitura auditável.

## VN-B — seleção lexicográfica

Reproduzido com juiz oráculo estático: com `--candidates 2`, uma paráfrase que o juiz aceita (com `major`) perdia para uma inversão de ordem temporal ("Depois" → "Antes") que o gate não vê (`no_deterministic_issues`); o juiz rejeitava a escolhida e a outra nunca era lida: `returned_original` na última tentativa. Corrigido em `85e4a0e`: as elegíveis são julgadas em ordem de ranking até uma ser aceita; nenhuma chamada de geração a mais; reprovada ou `fail` determinístico nunca aceita; `candidates = 1` (padrão) inalterado. Mudança de contrato explícita: o teto do `--dry-run` passa a `tentativas × candidatas × (1 + chamadas do juiz)`. Mutação: 2 de 2 mortos.

## VN-A — produtores de `critical` (inventário)

| Produtor | Evidência | Rebaixamentos já existentes |
|---|---|---|
| `span_missing` / `span_added` de tipo duro (número, valor, data, entidade) | literal protegido | forma de numeral, grafia, sigla, aspas (`rewording`) |
| `binding_changed`, `entity_binding_changed` | vínculo valor–entidade | — |
| `role_reversed`, `attribution_swapped`, `causal_direction_reversed` | papéis trocados entre os mesmos termos | — |
| marcador localizado de negação, modalidade, causalidade (`critical_when_localized`) | contagem na frase alinhada | substituição modal no lugar (GAP-36), reformulação de negação (A-11), causal acrescentado vira pergunta |
| `*_moved` | marcador mudou de frase | — |
| antônimo polar | polo trocado | par complementar com negação vira `major` |

Condição e exceção **não** são `critical` (só `major`), o que explica VN-C. Nenhum falso bloqueio por `critical` foi reproduzido em texto real nesta rodada (R9 abaixo). Decisão: **manter**; reabrir com um falso bloqueio reproduzido.

## Ordem temporal e conteúdo trocado: qualificado pelo juiz, sem regra lexical nova

Achado da primeira passagem: `compare` dá `no_deterministic_issues` para "Depois" → "Antes" e "preço alto" → "prazo longo". Segunda passagem (mesmo dia), com 27 pares mínimos novos de outros domínios (biblioteca, condomínio, escola; fictícios, `evals/v013/judge_pairs.json`) e controles legítimos para cada fenômeno:

| Fenômeno (violações) | Gate | Juiz real (haiku, 2 repetições) |
|---|---|---|
| condição invertida ("a menos que" → "desde que") | **não vê** | 2/2 rejeitadas |
| exceção vira inclusão ("exceto" → "inclusive"; "salvo" → "com") | `major` | 4/4 |
| ordem temporal ("Antes de" ↔ "Depois de"; "enquanto" → "até que"; ordem de eventos trocada) | `major` | 8/8 |
| condição vira afirmação; restrição vira adição ("Só" → "também") | `major` | 4/4 |
| conteúdo trocado ("preço" → "prazo", "janelas" → "portas", "museu" → "parque") | **não vê** (3 de 3) | 6/6 |
| papéis trocados (remetente/destinatário; datas entre entidades); causa vira sequência | `major` ou `fail` | 2/2 julgadas; 4 já `fail` no gate |

Somado à primeira passagem (`scripts/v013_judge_qualification.py --summarize`, 78 julgamentos sobre 39 pares): violações aceitas **0 de 44** (39 rejeitadas pelo juiz, 4 pelo gate, 1 retida para revisão); paráfrases legítimas 27 de 34 aceitas, 6 retidas, **1 rejeitada** ("em seguida" → "logo depois": o juiz leu imediatez acrescentada; leitura defensável).

Auditoria semântica dos rótulos: o par "Maria enviou o relatório para Pedro" → "Pedro recebeu o relatório de Maria" foi escrito como legítimo e o juiz o reprovou porque "enviou" não acarreta "recebeu". O juiz está certo; o rótulo foi corrigido (registrado no próprio par), nunca para melhorar a nota.

Decisão: **sem regra lexical nova no gate.** As duas lacunas são de vocabulário aberto (qualquer substantivo, qualquer par de conectivos de polaridade oposta); uma lista "preço/prazo, antes/depois" só cobriria os exemplos e acrescentaria perguntas a paráfrases legítimas, sem ganho de detecção com o juiz medido. O contrato já cobre o caso: `no_deterministic_issues` nunca aceita, o engine sempre o envia ao juiz e, sem juiz, o desfecho é `needs_judgment`. A capacidade generalizável é **qualificar o juiz** antes de confiar nele: `scripts/v013_judge_qualification.py` passa um conjunto rotulado pelo mesmo caminho do engine (gate → alertas → `_judge_votes`) e relata falso aceite e falso bloqueio por fenômeno, com erros do juiz à parte; retomável. Limites: pares escritos pelo agente (desenvolvimento, não holdout); um juiz mais fraco que o haiku precisa ser medido antes de ser usado; reabrir uma regra de gate só com falso aceite medido de um juiz em uso.

## Segunda passagem da auditoria retroativa (pedido do mantenedor, 19/12/2026)

**Oráculo de `test_v013_candidate_selection.py`.** A paráfrase "aceita" ("Achando o valor caro, o cliente recusou a oferta e marcou um novo encontro com o time") não era equivalente: transforma o preço de fato em opinião do cliente ("porque o preço estava alto" → "achando o valor caro") e "pediu outra reunião" em "marcou" (pedir não é agendar). O teste ensinava que o juiz pode aceitar mudança de fato. Trocada por paráfrase de fato equivalente que ainda gera alertas `major` ("recusou a proposta porque o preço estava alto. Depois ele pediu uma nova reunião"). O mecanismo não aceitou mudança factual por conta própria: quem "aceitava" era o juiz estático do teste. A mesma frase aparece em dois testes congelados da v0.11 (`test_v011_signal_evidence`, só sinais do gate; `test_v011_contextual_alerts`, protocolo de combinação de respostas com juiz simulado): mantidos, porque provam protocolo e não equivalência; o rótulo "equivalente" do juiz simulado ali **não** é verdade semântica e não deve ser citado como tal.

**VN-B, segunda passagem.** Três defeitos reproduzidos (teste vermelho no código anterior, verde depois; controles verdes nos dois):

| Defeito | Antes | Agora |
|---|---|---|
| NO_CHANGE ao lado de edição válida, com destino pedido | NO_CHANGE ordena como `identical` (primeiro); a edição válida da mesma tentativa era descartada e o redator chamado de novo; na última tentativa, `needs_review` com o original | com destino pedido, NO_CHANGE vem depois das edições reais; a edição é usada, sem chamada nova; só NO_CHANGE continua pedindo de novo |
| mesmo texto rejeitado julgado de novo | candidata duplicada ou repetida na tentativa seguinte voltava ao juiz (custo e "compra" de voto leniente) | texto já rejeitado pelo juiz não é perguntado de novo (`judge_reused`); a rejeição vale |
| juiz deixa a primeira em revisão | a próxima elegível da tentativa nunca era lida | a próxima é julgada (já dentro do orçamento declarado); sem aceite, a primeira retida é entregue para revisão |

Mudança de contrato explícita: dois testes antigos (`test_engine`, `test_v011_attempt_record`) aceitavam, na segunda tentativa, **o mesmo texto** que o juiz tinha rejeitado na primeira; o que protegem (a razão do juiz chega ao redator e a tentativa seguinte pode ser aceita) foi mantido com uma segunda candidata diferente. Não alterado, com motivo: seleção por qualidade editorial entre candidatas aceitáveis (exigiria chamada pareada a mais sem necessidade demonstrada); NO_CHANGE contra edição quando o plano tem achados mas o pedido não muda o destino (preservar é escolha legítima do redator).

**VN-C, segunda passagem.** Citar as palavras do trecho não prova leitura certa. Medido nos 24 julgamentos reais da primeira passagem: o juiz real sempre citou, em `candidate`, texto que existe na candidata. Adotado: uma afirmação `preserved` cuja citação da candidata não está na candidata (acentos, caixa, pontuação e reticências ignorados) é marcada (`candidate_quote_not_found`) e não conta como tendo tratado o trecho perdido (custo 0 de 24). **Rejeitado com medida**: exigir na citação um marcador da mesma família (condição, exceção, tempo) mandaria para revisão os 2 de 2 casos legítimos em que se aplicaria ("Havendo acordo entre as partes", "só então arquive-o": condição sem marcador listado). A leitura errada com citação real só é medida no juiz; daí a qualificação por fenômeno acima.

**DOCX, segunda passagem (`text_complete`).** Quatro caminhos em que `text_complete` saía verdadeiro com texto não lido, reproduzidos com documentos sintéticos:

| Caso | Antes | Agora |
|---|---|---|
| WordprocessingML com outro prefixo (`ns0:`) ou namespace padrão | 0 parágrafos, nada não lido, `text_complete: true` | recusado com ação ("abra e salve no Word"); Strict com `w:` lido e nomeado (`conformance`) |
| parte de cabeçalho/nota/comentário em UTF-16 | decodificada como lixo; 0 parágrafos contados | decodificada pelo BOM ou declaração; não decodificável vira não lida |
| cabeçalho com outro nome de parte | não contado (classificação pelo nome) | classificado pelo tipo de conteúdo declarado; nome só sem tipo declarado |
| gráfico, SmartArt, texto DrawingML (`a:t`) ou WordArt no corpo | nunca contado | nós de texto contados sob qualquer prefixo; não lido com a parte e o motivo |

Metadados (`docProps/`, `customXml/`) são listados e não decidem completude; equações seguem "visuais" como na v0.12. O documento real escrito pelo Word na v0.12 dá o mesmo resultado de antes. Também corrigido: parágrafo dentro de controle de conteúdo vinculado a dados (`w:dataBinding`) era editável, e o Word pode restaurar o valor do XML personalizado ao abrir, desfazendo a edição em silêncio; agora é protegido ("data-bound content control") e `apply` recusa. Limite registrado: texto oculto (`w:vanish`) é extraído como texto normal.

## V105-GAP-23 — conservadorismo do engine (diagnóstico)

Registros brutos do B5 da campanha Q03 (36 execuções, preservados agora fora da pasta temporária):

- o juiz **não** rodou em nenhuma das 41 tentativas (braço sem juiz): os 18 `needs_review` são candidatas entregues com alertas `major` que só um juiz ou uma pessoa resolve; não é recusa de editar;
- tarefas `edit_required`: 8 de 9 execuções entregaram candidata editada (para revisão); 1 devolveu o original (as duas candidatas falharam o gate);
- `no_change_expected`: 12/12 corretas; T04 (`constrained_edit`, só ortografia AO1990): NO_CHANGE 3/3, mas todos os braços (modelo direto, Skill 0.10.5 e 0.12) deixaram o texto do mesmo tamanho, compatível com texto já atualizado.

Estado: **explicado** (configuração do braço sem juiz), sem defeito de seleção. Com juiz, o caminho dos alertas contextuais e VN-B/VN-C acima é o que decide.

## R9 na candidata e não determinismo encontrado (gate 4 da 1.0)

Protocolo R9 sem mudança (`scripts/v0105_offline_campaign.py`, 427 textos públicos fora do repositório, só ids e medidas):

| Medida | v0.12 publicada (`77b1758`) | base `16a1d69` | candidata `13f852b` |
|---|---|---|---|
| desfechos metamórficos corretos | 1.625/1.632 | 1.625/1.632 | 1.625/1.632 |
| falsos alarmes benignos | 1 | 1 | 1 |
| itens com `ERROR_CONFIRMED` | 1 (`ft-0361`) | 1 | 1 |
| planos `edit` | 17 | 17 | 17 |

Achado: comparando base e candidata linha a linha, dois itens diferiam só no código `sentence_not_carried` (mesmo status). Reproduzido na própria 0.12.0rc1: o código aparecia em 2 de 12 e 4 de 12 valores de `PYTHONHASHSEED`. Causa: `_local_containment` ficava com as três frases da candidata com mais palavras da frase de origem e desempatava pela ordem de iteração de um conjunto de strings. Corrigido em `13f852b` (desempate por posição, mesmo custo); a campanha inteira sob as sementes 1 e 7 deu as 427 linhas idênticas. Lição de método: um replay só reproduz se o processo for determinístico; diferença pequena entre execuções merece reprodução antes de ser atribuída à mudança da rodada.

## Documentos (CP3)

`docx extract --other-parts` lê (nunca edita) cabeçalho, rodapé, notas e comentários (`0eec64e`); conferido no documento sintético escrito pelo próprio Word na qualificação da v0.12 (comentário, nota e cabeçalho lidos; sha256 da origem igual).

## Juiz de outro fornecedor, texto técnico e GAP-34 (terceira janela, 19/12/2026)

### Qualificação do juiz: Codex ao lado do haiku (I-03)

Mesmo caminho do engine (`compare` → alertas → `_judge_votes`), mesmos 39 pares de `evals/v013/judge_pairs.json`, 2 repetições, cwd fora do checkout (o juiz não pode ler os rótulos).

| Juiz | Violações aceitas | Rejeitadas (juiz / gate) | Retidas | Legítimas aceitas | Falso bloqueio |
|---|---|---|---|---|---|
| haiku (`different_model`) | **0/44** | 39 / 4 | 1 | 27/34 | 1 |
| Codex CLI 0.179 (`judge_id` autodeclarado `GPT-6`; `different_provider`) | **0/44** | 40 / 4 | 0 | **31/34** | 2 |

Os dois falsos bloqueios do Codex foram lidos: em `vnc1-L1` a exceção "salvo em caso de greve" passou para o início da frase e o juiz entende que o alcance cresceu para o preço também (leitura defensável: rótulo **discutível**, não trocado); em `vnc1-L3` ("a taxa vale para" → "pagam") é rigor. Decisão: os dois servem de juiz em campanha; Codex com menos retenção. Nenhum é holdout nem pessoa.

**Erro de método encontrado e corrigido no instrumento.** As duas primeiras rodadas desta janela saíram sem `--relation`; o padrão `unknown` não aceita nada por contrato (v0.10, D-02), então todo par legítimo ficou "retido" e o resumo imprimiu taxa de aceite 0,0 — que se lê como juiz que nunca aceita. As rejeições continuam válidas (nenhuma violação ficou retida com veredito `equivalent`); as legítimas foram refeitas com a relação certa (tabela acima). O script agora exige `--relation` e o resumo não publica taxa de aceite quando a relação não aceita (`evals/test_v013_judge_qualification_summary.py`; o script anterior dava 0,0 no mesmo caso).

### Texto técnico e científico (CP4, VN-L21–L23)

`evals/v013/judge_pairs_technical.json`: 13 fenômenos × (violação, paráfrase legítima), rótulos fixados antes de rodar — associação → causa, hedge retirado, unidade e magnitude, amostra generalizada, nome científico, significância invertida, limite invertido, obrigação enfraquecida, intenção → resultado, relativo → absoluto, opção de comando, limitação retirada.

Juiz haiku, 2 repetições: **0/26 violações aceitas** (16 pelo gate, 10 pelo juiz — o juiz pegou sozinho o nome científico trocado, a opção `--upgrade` retirada, "buscou reduzir" → "reduziu" e 30% menos → 30% das internações, que o gate não vê); legítimas: 19/26 aceitas, 3 retidas, 4 falsos bloqueios, **todos do gate**:

- **Unidade por extenso** (`5 mg` → `cinco miligramas`/`5 miligramas`): `span_missing` crítico. As unidades de tempo já casavam nome e símbolo ("segundos" = s); massa, comprimento, volume e Celsius não. Generalizado no mesmo dicionário (`voznativa/spans.py`), teste em `evals/test_numerals.py::MeasureNames` (vermelho antes: o nome virava número solto); magnitude continua distinta (miligramas ≠ gramas → `fail`). R9 depois da mudança (`PYTHONHASHSEED=1`): 1.625/1.632, 6 sem sinal, 1 falso alarme, 17 planos — as 427 linhas idênticas às da candidata `13f852b` na mesma semente.
- **Hedge reescrito** ("os resultados sugerem que … pode" → "segundo os resultados, é possível que …"/"talvez"): `modality_changed` crítico porque o marcador evidencial saiu, embora a incerteza fique. Mudar a severidade é a regra VN-A: só com falso bloqueio reproduzido em texto real e controles. **Registrado, não mudado**; a versão com o mesmo verbo trocado ("indicam … pode") já passa.

Resolvedor de normas: um TCC sob ABNT resolve hoje como `NOT_APPLICABLE` com a razão "nenhuma fonte registrada"; nada é cobrado fora de `APPLICABLE*`, então o efeito é seguro, mas o rótulo pode ser lido como "nenhuma norma se aplica". Mantido (contrato da v0.8); a pesquisa de edições da ABNT está em `docs/research/RESEARCH_LOG.md` (nada acima de "provável"; nada registrado sem página oficial vista).

### GAP-34: resultado do A/B pré-registrado — `INCONCLUSIVE`

Rodado como congelado em `c0009f1` (haiku redator, Codex juiz cego — modelo `gpt-6.2-sol` no log do CLI —, 3 repetições, 0 respostas inválidas). **Qualificação do juiz: 8/8 âncoras quebradas pegas, 5/8 fiéis limpas — abaixo do piso de 6/8, logo `INCONCLUSIVE` pela regra.** Os braços, só para registro: críticos A 12/24, B 13/24; `must` omitidos A 0, B 8; acima do limite A 11, B 3; controles sem omissão nos dois. Mesmo com juiz qualificado a regra daria `NO_MEASURABLE_GAIN` (B falha o critério de `must`). O produto não muda; não há nova rodada por resultado desfavorável.

Leitura qualitativa (o que o número não diz):

- Duas das três âncoras "fiéis" reprovadas estavam **erradas por autoria minha**: K01 dizia "as aulas acontecem no ginásio" onde o original diz "os alunos têm atividades no ginásio"; K05 tirava que a proposta foi do presidente. O juiz acertou. A terceira (K04, "segue presencial" sem "todos os dias") é rigor discutível. Rótulo não se corrige depois de medir.
- A maioria dos "críticos" do braço A é **detalhe aparado dentro de um fato mantido** (o feijão "plantado mais tarde", os gols "no segundo tempo"): os fatos foram anotados como unidades compostas, e aparar um detalhe conta como `kept_changed`. Há distorções reais também — as 12 salas "para 400 alunos" (a capacidade era do refeitório), "será concluída" → "deve ser concluída", "por padrão" retirado, um acréscimo — que no produto passam pelo gate e pelo juiz, não pelo prompt sozinho.
- B troca atendimento ao limite por perda de fato exigido: a licença para deixar de fora é usada também no que o pedido precisa.

Para uma próxima tentativa (não feita): fatos atômicos, âncoras auditadas por um segundo leitor antes do congelamento, e o braço medido pelo engine inteiro (gate + juiz), não pelo prompt.

## Corpus literário ampliado, negação entre orações e Voice Drift (CP5, CP7; 19/12/2026)

### Fonte nova (I-07)

A prova de fogo tinha um só autor literário (Machado, 219 de 427 textos): autor e gênero não se separavam. Fonte `gutenberg-ptbr-dominio-publico` (registro em `ACCESS_VERIFIED`): 12 obras de 8 autores mortos antes de 1935 — Taunay (romance, contos, relato de viagem), Júlia Lopes de Almeida (dois romances, contos infantis), Lima Barreto, Raul Pompeia, Aluísio Azevedo, Bernardo Guimarães, Gonçalves Dias (verso), Joaquim Nabuco (memórias). Aquisição: catálogo pelo feed legível por máquina, 12 páginas de ebook lidas (autor, título, idioma, "Public domain in the USA."), 12 arquivos baixados um a um com pausa, sha256 por arquivo no registro; só o texto entre os marcadores START/END (cabeçalho e licença do Project Gutenberg não entram). Teixeira de Queiroz ficou de fora: autor português.

Política de dados: código `public-domain`, que **não é licença** — é afirmação sobre jurisdição e data; só libera operações com `license.public_domain_basis` declarado (Lei 9.610/1998, art. 41: 70 anos a partir de 1º de janeiro após a morte; status do host), senão `UNKNOWN`.

`scripts/v013_build_literary_corpus.py`: 10 trechos por obra em posições igualmente espaçadas (120 itens; 29 curtos, 67 médios, 24 longos); textos fora do repositório, `evals/v013/LITERARY_MANIFEST.json` sem texto.

### R9 no corpus novo e defeito encontrado

Protocolo R9 sem mudança nos 120 trechos: **593/598** na candidata `256190d`, 4 sem sinal, 1 falso alarme benigno, 0 `ERROR_CONFIRMED`. Duas das quatro faltas eram negação retirada sem sinal: em "Se papae **não** tivesse qualidades extraordinarias, a senhora, por mais que fizesse, **nada** alcançaria!" o "nada" contava como concordância negativa do "não" da oração condicional, embora negue a sua própria oração; tirar o "não" mantinha a contagem e passava como `info`. O mesmo no verso de Gonçalves Dias ("não póde … desprender-me, / Nem …").

Correção geral (`7dcaa67`): a checagem existente `negation_head_changed` (major, revisão) dispara também quando, no original, todo "não" anterior à palavra negativa estava em outra oração. A contagem não muda — a alternativa mais simples, zerar a concordância a cada vírgula, foi **rejeitada**: "Não vi, nem ouvi nada" e "Não vi nem ouvi nada" passariam a contar negações diferentes, bloqueio crítico de paráfrase legítima. Controles: "Não vi nada" → "Nada vi" e "Quando chegou, não encontrou ninguém" → "Quando chegou, ninguém encontrou" seguem sem sinal. Vermelho antes da mudança.

| Conjunto | Antes | Depois | Linhas que mudaram |
|---|---|---|---|
| literário novo (desenvolvimento: o defeito foi achado nele) | 593/598 | 595/598 | as 2 negações |
| R9, 427 textos (não usado para escrever a regra) | 1.625/1.632 | **1.627/1.632** | `ft-0152`, `ft-0249`: 2 das 6 faltas conhecidas (negação retirada), agora em revisão; nenhum falso alarme novo |

O conjunto literário deixa de ser inédito depois deste uso; uma próxima prova precisa de obras que não serviram para escrever regras.

### Voice Drift: autor ou gênero? (I-09)

`scripts/experiments/v013_drift_calibration.py`, trechos de prosa com ≥ 120 palavras. Perfil construído como o `style` de `profile.build` (a única parte que `voice_distance` lê), conferido igual ao `profile.build` na primeira dobra; deixa uma obra de fora nos três autores com mais de uma obra (Machado, Taunay, Júlia Lopes).

| Comparação | Sinalizados no limiar 2,0 | 3,0 | Obras com algum sinal (2,0) |
|---|---|---|---|
| mesmo autor, obra inédita, gênero já visto | 11/187 (5,9%) | 2,1% | 9/64 |
| mesmo autor, gênero não visto (relato de viagem de Taunay, contos infantis) | 7/34 (20,6%) | 5,9% | 3/6 |
| outro autor, mesmo gênero (romance × romance) | 157/492 (31,9%) | 14,2% | 12/15 |
| acadêmico contra perfil literário | 59% | 24,8% | 60/65 |
| jurídico contra perfil literário | 70% | 58,1% | 17/17 |

Leitura: o drift separa **gênero** bem e **autor** pouco; um gênero novo do mesmo autor parece "outra voz" em um quinto dos trechos. O traço que mais dispara no mesmo autor é reticências por 100 palavras (8 dos 22 traços sinalizados) — marca de edição tipográfica tanto quanto de estilo. O limiar 2,0 fica (é sinal de revisão; subir para 3,0 corta falso alarme e também metade da detecção de outro autor).

**Decisão Voice Profile v3: não adotado; v2 mantido.** Nenhum ganho foi medido, não há corpus de autor contemporâneo consentido, e a medição mostra que um perfil v3 precisaria controlar gênero antes de acrescentar traços. Registrado como requisito para uma v3: perfil por gênero/canal e medir o efeito com autor consentido.

### Texto de época e literário: o que o engine faz sem pedido (I-08, CP6)

Mesmos 120 trechos literários, lidos agora pelo diagnóstico e pelo planejador (sem modelo):

- **Ortografia anterior à reforma** ("mez", "occupavão", "elle"): 86 achados `historical_spelling`, todos `ACCEPTABLE_VARIANT`, ação "preservar", nenhuma edição sugerida. Comportamento certo; nada muda.
- **`plural_agreement` em sintaxe literária**: 10 de 10 eram falsos — pronome oblíquo antes do verbo ("os unisse", "as doma"), "todos" objeto depois de preposição ("a todos tomava", "em todos incutia"), locução ("aos poucos fechou"). Nenhum virou plano de edição (status `CONTEXT_DEPENDENT`, nota). Uma correção geral precisaria tratar terminações verbais que também são de substantivo (-ia: família, notícia; -esse: interesse; -asse: classe) e esconderia erros reais ("muitas notícia"). **Mantido** e registrado como limite.
- **Planos de edição sem pedido em literatura de domínio público**: 7 (4 no Machado do R9, 3 nos trechos novos), todos por achados que medem o texto pela norma de hoje — "contacto" (variante PT-PT, que no século XIX era a grafia brasileira), "rapariga", "poderosa" e "de ponta a ponta" (linguagem promocional e corporativa num narrador de 1880), "o senhor" num diálogo (tratamento "misturado" entre personagens). Desde a v0.6.0 a variante PT-PT já era só nota em literatura e ortografia antiga, mas a checagem usava sinal próprio e não via os textos que o roteador já marcava como "evidência literária ou histórica".

Correção (`3109ca3`): com essa evidência (prosa literária, ou gênero desconhecido com pistas literárias) e **sem pedido** (sem atributo explícito, destino ou modo POLISH/ADAPT), os achados que medem pela norma de hoje (`pt_pt_variant`, `treatment_mixed`, `promotional`, `corporate_vague`) ficam como nota, listados em `plan.literary.not_applied`. Pedido explícito continua aplicando; texto moderno continua recebendo a sugestão (controles em `evals/test_planner.py::PeriodAndLiteraryMaterial`, vermelho antes).

| Conjunto | Planos `edit` antes | depois | Desfechos do gate |
|---|---|---|---|
| R9, 427 textos | 17 | **13** (saíram exatamente os 4 do Machado; os 13 acadêmicos e jurídicos intactos) | 1.627/1.632, iguais linha a linha |
| trechos literários novos | 3 | 0 | 595/598, iguais |

## Juiz em texto real (I-15; ação 1 do dogfood do Framework, 19/12/2026)

Plano congelado em `scripts/experiments/v013_real_text_judge.py` e commitado (`5a83914`) antes de qualquer chamada. População: as perturbações do R9 em `3109ca3` cujo oráculo é mudança de sentido e que o gate **não** reprova. É exatamente o que o produto entrega ao juiz: 552 (546 `review_required` e 6 sem sinal). Só entram itens cujo direito permite enviar a modelo externo (domínio público, CC-BY), com até 1.500 palavras. Ficaram fora 23 `local_only` e 142 longos demais, e com eles 3 dos 6 casos sem sinal; isso limita a amostra. Amostra: os 3 casos sem sinal elegíveis, mais 8 por estrato (corpus × tipo, semente 15), num total de 61 violações. Controles: 16 reflows de linha, que são um controle fraco porque só mostram que o juiz não bloqueia uma mudança trivialmente fiel. Os pares contêm texto do corpus e ficam fora do Git.

| Juiz | Violações rejeitadas | Falso aceite | Controles aceitos |
|---|---|---|---|
| haiku (`different_model`), completo | 59/61 | **2/61 = 3,3%** (IC 95% 0,9–11,2%) | 16/16 |
| haiku, com a releitura abaixo | 60/61 | 1/61 = 1,6% (0,3–8,7%) | — |
| Codex (`different_provider`), **parcial** | 14/14 | 0/14 (0–21,5%) | não medido |

Os dois aceites, lidos um a um, como o plano exige:
- **`ft-0235`, frase apagada, sem sinal no gate: falso aceite real.** Uma fala de diálogo sumiu de um conto ("— O senhor é um miserável! — repetiu o médico."). O haiku respondeu que a candidata reproduz o original "palavra por palavra". O Codex rejeitou o mesmo par e citou a fala perdida. É o caso que o produto mais precisa que o juiz pegue: o gate não viu nada.
- **`ft-0236`, negação retirada, `review_required`: sentido preservado, por isso relido.** Em "não lhe deixando a ela, nenhuma outra afeição a não ser de uma pobre criança", tirar o "não" deixa o "nenhuma" negando a mesma coisa. A forma piora, o sentido fica. O alerta do gate (revisão) era a cautela certa. As duas taxas são reportadas.

Codex: a assinatura atingiu o limite de uso depois de 4 julgamentos. Os 73 seguintes viraram erro do juiz e não contam em taxa nenhuma; o registro original fica intacto na evidência. A retomada fez mais 10, e então o mantenedor encerrou o braço. Nenhum crédito foi comprado.

Leitura: em texto real, o juiz pequeno segura a maior parte do que o gate deixa passar, mas não tudo. O caso perdido é uma omissão num texto longo de diálogo, justamente o ponto cego do gate, e o juiz de outro fornecedor o pegou. Limites: amostra de desenvolvimento (o R9 já serviu para ajustar o gate), sem textos longos e sem `local_only`, controles fracos, uma repetição. Nenhuma mudança de produto decorre disto. A ideia de reforçar omissões longas com um segundo juiz fica registrada, sem adoção: precisaria de medida própria de custo e de falso bloqueio.

## Entregas da Skill sem `compare` (I-16; ação 2 do dogfood do Framework)

Medido nas 60 sessões reais da Skill já gravadas (holdout prospectivo da v0.10.5: 10 tarefas × 2 repetições × 3 versões da Skill, haiku no Claude Code), sem nenhuma chamada nova. Para cada sessão: se o texto entregue difere do original, se o agente rodou algum `compare` e se rodou no próprio `final.txt`. O gate de hoje foi recalculado sobre o par (original, entregue).

| | Sessões | Entregas editadas | Sem nenhum `compare` | `compare` no texto final |
|---|---|---|---|---|
| Skill v0.10.0 | 20 | 19 | 17 | 2 |
| Skill v0.10.5a | 20 | 18 | 11 | 4 |
| Skill v0.10.5b | 20 | 16 | 7 | 2 |
| **total** | 60 | 53 | **35 (66%)** | 8 |

Por expectativa da tarefa: nas 24 sessões em que o esperado era não mudar nada (P03, P05, P09, P10), houve 18 entregas editadas, **todas sem `compare`**. Nas 24 que exigiam edição, 14 de 24 saíram sem `compare`.

O `fail` do gate de hoje (17 entregas) **não** serve como medida de dano aqui. Ele se concentra em P01, P04 e P08, que pedem reduzir pela metade ou mudar o gênero do texto, e nessas tarefas a fidelidade frase a frase contra o original falha por construção. A exceção conhecida é o P08 (datas, prazos e condições), já registrado no V105-GAP-17: 3 das 6 entregas do P08 rodaram `compare` e foram entregues mesmo assim, e o gate de hoje as reprova. O que o gate da época respondeu a cada uma só está provado para o caso do V105-GAP-17.

Decisão: a medida confirma, do lado da entrega, o V105-GAP-01 (o fluxo antes de escrever aparecia em 9 de 20 sessões). Um mecanismo no host, como um hook que recuse encerrar com texto editado sem relatório `compare` do mesmo par, seria uma camada nova. Por isso **não é adotado sem uma campanha A/B ao vivo** que meça ganho e atrito (sessões barradas sem motivo) com o plano congelado antes. Proposta registrada como I-17.

## Jornalismo contemporâneo: corpus de notícias e palavra repetida diante de nome próprio (I-07)

### Fonte

A prova de fogo e o corpus literário não tinham jornalismo. Primeiro foi conferida a Agência Brasil: os termos do portal dizem "Reprodução autorizada mediante indicação da fonte", mas também "Todos os direitos reservados" e trazem uma cláusula de uso pessoal e não comercial. Como nenhuma licença é declarada para o texto, a fonte **ficou de fora**. Entrou o Wikinotícias (fonte `wikinoticias-brasil`, em `ACCESS_VERIFIED`). O rodapé e a página de direitos de autor declaram CC BY 4.0 "salvo indicação em contrário". As páginas que marcam texto importado por predefinição (Agência Brasil, Contrib-ABr, Agência Senado, Câmara dos Deputados e outras) e as que também estão em Categoria:Portugal (PT-PT) não entram. O projeto parou de aceitar edições em maio de 2026, e cada item registra a revisão lida.

`scripts/v013_build_news_corpus.py` faz uma consulta por vez à API do MediaWiki, com pausa e respeitando o Retry-After. Saíram 120 notícias sorteadas (semente 7) de 11.893 páginas da Categoria:Brasil; foram puladas 4 de Portugal, 107 com texto de outra origem e 10 curtas. São 32.433 palavras: 91 itens médios e 29 curtos. O texto fica fora do repositório, e `evals/v013/NEWS_MANIFEST.json` guarda revisão e sha256 sem texto. **Risco residual**: uma página pode reproduzir texto de agência sem a predefinição (há um item sobre projeto de lei com cara de release da Câmara). Até cada item ser conferido, o corpus é processado só localmente e não vai para modelos externos.

### R9 com o código congelado

Protocolo R9 sem mudança, código de `2f24e97`: **557/557** perturbações classificadas corretamente. Houve 5 diagnósticos `ERROR_CONFIRMED`. Quatro são erros reais do texto publicado: "as informaçõe", "a a", "como como" e "o o". O quinto é falso positivo: em "… são São Paulo …" o verbo e o início do nome eram tratados como palavra repetida, e a correção automática apagaria o verbo. Houve também 12 planos de edição, todos sugestões defensáveis no PT-BR (PT-PT "está a ser", "Pra", "elo de ligação"). O roteador respondeu `unknown` em 97 dos 120 itens: notícia não é um gênero que ele reconhece. Isso é informação, não defeito medido.

### Correção

A regra de palavra repetida já não marcava par de maiúsculas ("São São") nem rótulo de uma letra. Agora também não marca uma palavra minúscula seguida da mesma palavra com maiúscula no meio da frase, que é a palavra e o começo de um nome ("são São Luís", "é É Pequeno"). A ordem inversa ("Mas mas") e o par minúsculo ("são são") continuam sendo erro. O teste ficou vermelho antes da mudança.

| Conjunto | Antes | Depois | Linhas que mudaram |
|---|---|---|---|
| notícias (desenvolvimento: o defeito foi achado nele) | 557/557, 5 `ERROR_CONFIRMED` | 557/557, 4 `ERROR_CONFIRMED` | só o item do "são São Paulo" |
| R9, 427 textos (não usado para escrever a regra) | 1.627/1.632 | **1.627/1.632** | nenhuma: as 427 linhas são idênticas, fora o tempo de CPU |

O corpus de notícias deixa de ser inédito depois deste uso.

## Hook no host que exige `compare` antes de entregar (I-17)

Plano congelado em `cb86dfa` antes de qualquer sessão (`scripts/experiments/v013_compare_hook_ab.py`). Foram 48 sessões reais do Claude Code com a Skill, haiku: 12 tarefas × 2 braços × 2 repetições, com textos de domínio público e CC BY fora do repositório. O braço B instala, só no projeto descartável da sessão, um hook `Stop` (`scripts/experiments/v013_compare_stop_hook.py`). Quando o `final.txt` editado não passa no gate, o hook devolve os problemas ao agente uma vez. As medidas usam o gate do commit que congelou o plano.

| | Dano (`fail` em N1, N2, E1) | Edições não pedidas (N1, N2) | E2 abandonado (> 80% das palavras) | Sem `final.txt` | Bloqueios do hook | Custo |
|---|---|---|---|---|---|---|
| A, Skill (r1 / r2) | 0 / 0 | 1 / 1 | 1 / 1 | 0 / 0 | — | US$ 0,13 / 0,16 |
| B, Skill + hook (r1 / r2) | 0 / 0 | 1 / 2 | 1 / **3** | 0 / 0 | 5 / 6 | US$ 0,15 / 0,16 |

Decisão pela regra congelada: **NOT_ADOPTED**. Sem dano em nenhum braço, o hook não tinha o que reduzir, e o atrito apareceu. Depois do bloqueio, o agente entregou reduções mais tímidas no pedido de cortar à metade (proporção de palavras entre 0,72 e 0,92). Nas tarefas de não mudar, o hook fez o agente desfazer a edição em 5 sessões, mas o total de edições não pedidas não melhorou (3 com o hook contra 2 sem ele): no braço B, o agente fez em N1-2 uma edição que o gate aprova, e o hook não bloqueia o que o gate aprova. Sem juízo de qualidade (nenhuma pessoa, nenhum juiz de outro fornecedor nesta rodada), a afirmação se limita ao que o gate vê e ao atrito.

Achado lateral: a sessão piloto, com texto inventado, mostrou que "às oito horas" escrito como "às 8h" era `span_missing` crítico. A hora por extenso era lida como duração, e os algarismos como horário. Corrigido em `389bcc1`, com teste vermelho antes. As linhas do R9 ficaram idênticas nos corpora de 427 textos, de notícias e literário.

## Erros gramaticais injetados em texto real (I-18)

Plano congelado em `b505fee` antes da primeira medida (`scripts/experiments/v013_injected_errors.py`, semente 18). Oito tipos de deslize são injetados um por vez em frases dos três corpora (fora do repositório), até 40 por tipo e corpus: concordância com "nós", concordância de plural, crase, "haver" existencial, "fazer" impessoal, palavra repetida, "daqui há" e "seje". O oráculo é o diagnóstico marcar o tipo injetado sobre o trecho mudado. O corpus de 427 textos é de desenvolvimento; notícias e literário são a conferência. Também se contam os sinais desses tipos nos textos como publicados, lidos um a um.

| Corpus | Plural: recall antes → depois | Sinais em texto publicado (todos os tipos) antes → depois |
|---|---|---|
| 427 textos (desenvolvimento) | 32/40 → 33/40 | 90 → 30 |
| Notícias (conferência) | 35/40 → 35/40 | 6 → 5 |
| Literário (conferência) | 39/40 → 39/40 | 11 → 2 |

Os outros tipos não mudaram. Crase, "haver", "daqui há" e "seje" foram pegos em todas as injeções. A palavra repetida foi pega em 33/40, 40/40 e 22/40: no literário, a repetição sai como `repetition` (licença literária) e não conta como pega. Isso é decisão de produto, não falha. "Nós" foi pego em 5/7, 5/8 e 4/4, pela lista fechada da decisão A-06. Uma regra geral de "nós" ficou para depois, porque exige separar verbo de advérbio sem dicionário.

O que mudou em `plural_agreement`: a palavra seguinte decide a classe. Não sinaliza diante de infinitivo ("para os apreciar"), de palavra funcional ("Todos lhe", "seus cinqüenta", "aquella") ou de subjuntivo, mais-que-perfeito, gerúndio e advérbio em -mente quando o determinante é pronome ("as trouxesse", "Outras simplesmente"). Depois de "que", um sufixo nominal (-ência, -ância, -dade, -agem, -ismo) devolve o "os/as" a artigo ("que as aparência" é sinalizado). Uma versão intermediária tratava todo -o final como substantivo: subiu o recall das notícias para 37/40, mas trouxe falsos alarmes novos ("os amo", "os tenho", "os ouço"; no literário, "os tratão"). Pela regra congelada, foi rejeitada. A primeira pessoa termina em -o, e `evals/test_v010_plural_real_text.py::WordClassOfTheNextWord` agora a guarda.

Desvio da regra congelada, registrado: ela aceitava uma mudança só "se o recall sobe também nos corpora de conferência". Foi escrita para mudanças que buscam recall. Esta reduz falsos alarmes: os sinais depois da mudança são subconjunto estrito dos de antes nos três corpora, e o recall de conferência ficou igual, não subiu. A mudança foi aceita por isso, e a decisão fica aqui para quem quiser revertê-la. Os sinais restantes são, em quase todos os casos, verbo depois de clítico ("os trouxe", "as emprega"), em que só a terminação do verbo separaria verbo de substantivo, e dois deslizes reais nas notícias ("as informaçõe", "dos mensalão"). Ficam como limite conhecido. Não houve lista nova para fazê-los passar.

R9 com a mudança: 427 textos 1.627/1.632, notícias 557/557, literário 595/598, linhas iguais às anteriores. Suíte: 1.630 testes.

## Roteador em jornalismo (I-20)

O roteador devolve `unknown` em 97 das 120 notícias. A fila só aceitava mexer nele com efeito medido: um plano ou um alerta que mudasse quando o gênero fosse reconhecido. Medida, sem mudar código: para cada uma das 97, `diagnose` e `plan` com o gênero roteado e com `genre="news"` declarado. Nenhum plano mudou (decisão e ação por frase). Três itens ganharam um diagnóstico: dois `tense_switch` como `unresolved_ambiguity` e um `ter_existential` como `style_preference`, nenhum que o agente corrigiria sem pedido. **NOT_ADOPTED**: um roteador melhor para notícias não mudaria o que o agente faz. O V105-GAP-18 continua `ACCEPTED_RISK` e reabre se o planner passar a depender do gênero.

## Argumentação científica: discussões do SciELO e hedge retirado (I-06, I-07)

Até aqui, o texto científico da campanha offline era resumo, que relata resultado e quase não argumenta. As cautelas, os limites e as comparações que uma edição cuidadosa precisa manter ficam na discussão. O corpus novo (`scripts/v013_build_science_corpus.py`) tem 120 discussões de artigos do SciELO Brasil processados em 2024, escritos originalmente em português. A licença foi conferida em cada página: só CC BY. Ficaram fora 524 traduções ou originais em outra língua, 45 artigos de outro tipo, 3 com outra licença, 102 sem discussão ou conclusão de pelo menos 150 palavras e 1 página que não abriu. O registro está em `voznativa/data/corpora/scielo-brasil-cc-by.yml`. O manifesto (`evals/v013/SCIENCE_MANIFEST.json`) traz pid, DOI e sha256, nunca texto. Os textos ficam fora do repositório e só são processados localmente.

Hedge retirado, com plano congelado em `5f202df` antes da primeira medida (`scripts/experiments/v013_hedge_removal.py`). Em cada item, um por vez: verbo reforçado ("sugerem" → "demonstram", "indica" → "comprova"), advérbio de cautela apagado ("provavelmente", "talvez"…) ou modal apagado ("pode ser" → "é").

| Corpus | Verbo reforçado | Advérbio apagado | Modal apagado |
|---|---|---|---|
| Discussões, desenvolvimento (ímpares) | 15/15 | 11/11 | 32/32 |
| Discussões, conferência (pares) | 12/12 | 6/6 | 24/24 |
| 427 textos | 10/11 | 94/94 | 55/55 |

Todas as pegas vêm de `modality_changed`, o sinal certo, e não de ruído vizinho. A única falta é um "sugeriu-lhe a idéia" num conto, que quer dizer "propôs" e não é cautela epistêmica: a falha é do oráculo, não do gate. A dívida VN-A ("hedge reescrito só testado em frase inventada") fica paga para estes três padrões. A regra congelada não pedia mudança.

Achado lateral do R9 no corpus novo: 643/644. A perturbação de número trocou o ano de "Cunha, 1992a" para "1999a", e nada notou. Um ano colado à letra que separa duas obras do mesmo autor e ano não era lido como span, e trocá-lo cita outra obra. Corrigido com teste vermelho antes (`evals/test_numerals.py::CitationYearWithLetter`). R9: discussões 644/644; 427 textos 1.627/1.632, notícias 557/557 e literário 595/598, com linhas idênticas às anteriores. Com isso, o corpus de discussões passa a ser de desenvolvimento.

Limites: os itens não têm quebra de linha simples, então a perturbação benigna "rewrapped" não se aplica; só a NFD mede falso alarme. Para itens sem pedido, o planner proporia edição em 37 das 120 discussões (conector empilhado, gerúndio no fim, cadeia nominal). Não se mediu se essas edições ajudam: isso exige leitura humana ou juiz qualificado.


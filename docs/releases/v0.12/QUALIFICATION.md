# Qualificação da v0.12.0

> VN12-CP6/CP7, 14/12/2026. Revisão de código qualificada: **`a6c90fc`** (árvore limpa; pacote `0.12.0rc1`); os commits seguintes só mudam documentos e evidências (conferido por `git diff --name-only`). Fechamento autorizado pelo mantenedor em 14/12/2026: Q03, dogfood e CI final rodados depois disso, sobre a revisão efetiva. Critérios congelados em [`PLAN.md`](PLAN.md) antes de qualquer mudança de comportamento: Q01–Q13 herdados da v0.11 sem alteração, D1–D6 acrescidos. Estados por ID em [`TRACEABILITY.md`](TRACEABILITY.md).

## Decisão

**`0.12.0rc1`, release candidate, não estável.** A regra congelada pede a regra da v0.11 satisfeita **e** D1–D6 PASS. D1–D6 passam e Q03 foi medido com o protocolo congelado (ganho sobre o modelo sozinho; nenhum ganho mensurável sobre a v0.10.5). A regra da v0.11 continua não satisfeita: Q05 espera decisão do mantenedor sobre a exposição histórica, e revisão humana cega e holdout independente dependem de pessoas reais. Nenhuma afirmação de superioridade linguística, de suporte universal a documentos ou de auditoria integral de privacidade. Merge, tag e GitHub Release são decisões posteriores do mantenedor; PyPI não é publicado.

## CI final

`workflow_dispatch` autorizado no fechamento, uma execução: **run 49217943825, em `102b94e`, 8/8 success** (14/12/2026, 05:14–05:18 UTC).
- Testes 3.11, 3.12 e 3.13 em Ubuntu e Windows: 1.564 testes por job, `OK`. No Ubuntu há 5 pulados, todos de recursos só do Windows (caminhos curtos 8.3, junções); no Windows, 1.
- Pacote (sdist → wheel → venv limpo) nos dois sistemas.
- Suíte semântica de desenvolvimento completa.
- Revisão humana assinada por pseudo-terminal real no Linux: `tty_exit_code` 0, `signed` true, status final `accepted_by_human`; sem terminal, recusa com código 64. É o gate `review:pty`, que fica `NOT_RUN` no Windows local.

Este registro entra num commit só de evidência depois da execução (`scripts/ci_evidence.py`, caminho declarado), sem mudar código.

## Critérios D (documentos e compatibilidade)

| ID | Estado | Evidência |
|---|---|---|
| D1 original intocado | PASS | `apply` e `pdf annotate` conferem o sha256 da origem antes e depois e o devolvem; testes de falha injetada e de origem intacta (`evals/test_v012_documents.py`); conferência no Word: origem idêntica ao fim |
| D2 cópia efetiva | PASS | a cópia é escrita em arquivo parcial, relida e checada (partes, parágrafos protegidos, formatação, texto de cada edição) antes da troca atômica; no Word 16 por COM ([`word_check.json`](word_check.json)): original escrito pelo próprio Word (comentário, nota, tabela, cabeçalho, revisão), cópia aberta só leitura sem reparo, 12 parágrafos, 2 revisões, 1 comentário, 1 nota, 1 tabela e 1 página dos dois lados, PDF renderizado com as mesmas páginas |
| D3 falha e retomada | PASS | falha na escrita não deixa arquivo final nem parcial; sobrescrita que falha mantém a cópia anterior; repetir a operação dá o mesmo documento (testes nomeados assim) |
| D4 cobertura honesta | PASS | `coverage` por parte (lida ou não, só contagens) e por tipo de elemento do corpo; `text_complete` falso quando há texto fora do alcance; `visual_complete` nunca afirmado; PDF lista páginas sem camada de texto e com imagens |
| D5 pacote inseguro | PASS | macro, assinatura digital, objeto incorporado, ActiveX e relação externa relatados sem executar nem buscar nada; documento assinado não é editado; contêiner criptografado ou `.doc` legado, nome de parte absoluto ou com `..`, partes demais e bomba de descompressão recusados com mensagem acionável; DTD e entidades já eram recusados (`evals/test_v09_docx.py`) |
| D6 compatibilidade | PASS | comandos, códigos de saída e campos JSON existentes iguais (campos só acrescentados; teste `test_old_fields_are_unchanged`); suíte herdada verde |

Mutação dirigida dos guards novos de documentos: 9 de 9 mutantes mortos. Dois sobreviveram na primeira bateria: a mensagem de erro casava ".doc" no próprio nome do arquivo, e a releitura da cópia não era exigida. Os dois testes foram fortalecidos antes do commit.

## Critérios Q (herdados da v0.11)

| ID | Estado | Evidência |
|---|---|---|
| Q01 | PASS | matriz por ID desta rodada em [`TRACEABILITY.md`](TRACEABILITY.md); `git diff 52395e1 a6c90fc -- evals/v0105/prospective_tasks.json evals/v0105/live_tasks.json` vazio; nenhum caso congelado editado |
| Q02 | PASS | `qualify --scope release --offline` em `a6c90fc`: `semantic:dev`, `semantic:holdouts:safety`, `semantic:holdouts:strict`, `decision:regression`, `router:regression` PASS; `mod-006` continua `fail` |
| Q03 | PASS (medido) | campanha B0/B3/B4/B5 × 3 com juiz cego `codex exec` (`gpt-6.2-sol` observado), duas ordens, âncoras; resultado: **GAIN** da Skill v0.12 sobre o modelo sozinho, **NO_MEASURABLE_GAIN** sobre a Skill v0.10.5 e do engine sobre o modelo; fidelidade da Skill v0.12 não pior que a da v0.10.5. Detalhes abaixo e em [`q03_campaign.json`](q03_campaign.json) |
| Q04 | PASS | conjunto congelado de diagnóstico verde na suíte; R9 no corpus real local (tabela abaixo): falsos alarmes não pioram em relação à v0.10.5 (1 → 1), `ERROR_CONFIRMED` 2 → 1. O item restante (`ft-0361`) é um dos dois falsos alarmes já existentes na v0.10.5 e continua aberto |
| Q05 | PARTIAL | testes do contrato privado verdes; `privacy_gate --base origin/main` com a lista de termos privados: PASS nos 10 commits da rodada. `--tree` mostra só as fixtures sintéticas já conhecidas (credenciais FAKE, e-mails de exemplo, nomes de usuário inventados); nenhum termo privado em nenhum dos 969 arquivos. A decisão sobre a exposição histórica (V011-GAP-28) continua com o mantenedor |
| Q06 | PARTIAL | na campanha Q03, a Skill foi invocada sem ser citada em 35 de 36 sessões (v0.12) e 34 de 36 (v0.10.5). Sessão isolada: Claude Code 2.1.317, modelo haiku, n = 1, Skill instalada fora do checkout (SKILL.md idêntico ao de `eb3686a`), pedido sem citar a Skill: ativação espontânea, `compare` rodado, `review_required` relatado com honestidade, quatro erros de escrita corrigidos no registro do texto; `plan` e o relatório HTML pulados; US$ 0,0077 e 15,5 s. Codex como host da Skill não foi exercitado nesta rodada (o CLI existe; ver errata): `NOT_RUN`. Sem non-trigger nem coexistência nesta rodada |
| Q07 | NOT_RUN | piloto de voz adiado (VN12-07 DEFERRED) |
| Q08 | PASS | D1–D3 acima; render no Word observado |
| Q09 | PASS | `evals/test_v011_detector_isolation.py` verde na suíte (nenhum módulo do produto refere os detectores; `compare` e `rewrite` num interpretador novo não os carregam); nada live |
| Q10 | PARTIAL | juiz de outro fornecedor executado pelo harness e observado (`gpt-6.2-sol`, 36 conjuntos × 2 ordens; âncora quebrada detectada em 36/36); revisão humana cega `NOT_RUN` (depende de pessoas reais) |
| Q11 | PASS | Assertiva 1.2.0 (com execução) e Derivanta Engine 0.1.0 (`inspect`, rastreabilidade, `compare` base × final) executados de verdade sobre `e20e55f`; checklist de release do Derivanta Framework aplicado. Nenhum defeito nos dois sentidos; seção abaixo |
| Q12 | PASS | suíte completa em `a6c90fc`: 1.561 testes, 3 pulados, 753 subtestes, 0 falhas; `validate_package` PASS; sdist → wheel → venv → smoke PASS (`qualify`); mutação dirigida (documentos 9/9; GAP-36 abaixo); `compare` em 17.600 palavras **1,003×** a v0.10.5 em CPU (1,017× em tempo de parede), mínimo de 5 rodadas intercaladas × 3 chamadas, mesmo documento do teste `test_v08_compare_perf` |
| Q13 | PASS | esta decisão, por SHA, com limitações explícitas; nenhuma publicação sem autorização |

`qualify --scope release --offline` em `a6c90fc` (árvore limpa): todos os gates locais PASS. Veredito `INCOMPLETE` (código 3) por `review:pty` (só roda no Linux; PASS no CI final), `ci:github-actions` (`INCONCLUSIVE` offline; CI final 8/8 acima), e por `holdout:independent` e `review:blind-human`, que continuam `NOT_RUN` porque dependem de pessoas reais.

## Q03: campanha de ganho editorial (protocolo congelado da v0.11)

Autorizada no fechamento. A disponibilidade do Codex foi verificada uma vez: `codex-cli 0.177.4`, com login ChatGPT, vem com a extensão do VS Code. A rodada anterior desta qualificação só procurou no PATH (ver errata).

- **Braços.** B0: modelo direto (`claude -p`, haiku, só o pedido e o texto). B3: Skill v0.10.5 (`52395e1`) numa sessão real do Claude Code. B4: Skill v0.12.0rc1 (`e20e55f`), idem. B5: `voznativa rewrite` com o mesmo modelo. 12 tarefas de desenvolvimento (`evals/v0105/live_tasks.json`), textos de domínio público e CC BY fora do repositório com hash conferido, 3 repetições: 144 execuções, US$ 1,23 de escritor; juiz sem custo em US$ (assinatura do Codex).
- **Juiz.** `codex exec`, cego a braço e versão, duas ordens por conjunto, âncoras `A0_original` e `A9_broken`. A âncora quebrada foi pega em 36 de 36 conjuntos; efeito de posição médio de 0,12 a 0,21 ponto por eixo.
- **Regra de análise** fixada antes de existir qualquer nota (sha256 `d6d31d8e…`, 04:56Z; texto completo no JSON). O conjunto principal é o literal de "tarefas que exigem edição" (`edit_required`: T06, T07, T10). A nota editorial é a média de pedido, naturalidade e língua. Há ganho se a diferença for positiva em ≥ 2 de 3 repetições e a média passar da variação do B0 entre repetições.

| Braço | Nota editorial por repetição (principal) | Fidelidade (tarefas com edição) | Erro crítico (tarefas com edição) | Sem mudança mantido (T02, T03, T11, T12) |
|---|---|---|---|---|
| B0 modelo direto | 3,94 / 3,78 / 3,72 | 2,88 / 2,94 / 3,19 | 75% / 75% / 63% | 1/4 em cada repetição |
| B3 Skill v0.10.5 | 4,28 / 4,06 / 4,11 | 4,69 / 4,13 / 4,69 | 6% / 31% / 6% | 3/4 em cada repetição |
| B4 Skill v0.12.0rc1 | 4,17 / 4,06 / 4,22 | 4,75 / 4,31 / 4,38 | 6% / 19% / 25% | 3/4, 4/4, 2/4 |
| B5 engine | 3,61 / 4,17 / 4,00 | 4,50 / 4,44 / 4,63 | 19% / 25% / 6% | 4/4 em cada repetição |

| Comparação | Diferenças por repetição | Ruído | Veredito |
|---|---|---|---|
| B4 × B0 | +0,22 / +0,28 / +0,50 (3 de 3) | 0,22 | **GAIN** |
| B3 × B0 | +0,33 / +0,28 / +0,39 (3 de 3) | 0,22 | GAIN |
| B5 × B0 | −0,33 / +0,39 / +0,28 (2 de 3) | 0,22 | NO_MEASURABLE_GAIN (média 0,11) |
| B4 × B3 | −0,11 / 0,00 / +0,11 | 0,22 | **NO_MEASURABLE_GAIN** |
| Guarda de fidelidade B4 × B3 | fidelidade 4,48 × 4,50 (tolerância 0,56); crítico 17% × 15% (tolerância 25 pontos) | — | não pior |

**Leitura.** Usar a Skill, nas duas versões, melhora o texto em relação ao modelo sozinho. A diferença maior está na fidelidade: o modelo direto erra o sentido em dois terços a três quartos das tarefas com edição. **A v0.12 não é melhor que a v0.10.5 em qualidade editorial**: as mudanças desta rodada são de segurança, documentos e falsos alarmes, e a campanha confirma que elas não pioraram a escrita.

Limites:
- O conjunto principal tem só 3 tarefas por repetição.
- A margem do ganho (0,33) é da ordem do efeito de posição do juiz (~0,19).
- O escritor é um modelo só (haiku), e o juiz é um modelo, nunca uma revisão humana.
- As tarefas são de desenvolvimento, já vistas em rodadas anteriores; não há holdout independente.
- O oráculo congelado de T02/T03 segue em disputa com o juiz (AUDIT da v0.11).

## Dogfood final (Q11), focado nas mudanças da rodada

Ferramentas instaladas num ambiente separado, a partir de worktrees do `origin/main` de cada uma; os checkouts locais não foram alterados.

- **Assertiva 1.2.0** (`d5acaed`), `audit --execute --changed-since ac3b74e` sobre `e20e55f`. A seleção foi ampliada para a suíte inteira, e a ferramenta disse por quê: as mudanças em docs e no manifesto não se ligam a testes. O unittest nativo, numa cópia isolada, deu PASS em 2.239 invocações. Na wheel `voznativa-0.12.0rc1`, build, install, import, testes e fechamento de dependências deram PASS. Dois achados `info`: o inventário estático difere do nativo (o nativo é a autoridade), e 5 passos do CI ficam como UNKNOWN em vez de adivinhados. Não evidencia força de mutação nem a execução do CI. A mutação dirigida desta rodada cobre a primeira; o CI final, abaixo, cobre a segunda.
- **Derivanta Engine 0.1.0** (`37ba01a`, framework `218761d`), `inspect --maintainability --traceability`. Os 8 requisitos da rodada (D1–D6, V011-GAP-36, quebra de linha) aparecem como `LINKED_STATIC`, com 28 de 28 ligações para testes definidos; a execução é do Assertiva e da suíte. `compare` entre `ac3b74e` e a revisão final, com o mesmo alvo: 8 achados novos, 279 persistentes, 1 ausente, todos `INFO`/`HYPOTHESIS`. Leitura no contexto:
  - quatro "definições não referenciadas" são classes `TestCase` descobertas dinamicamente pelo unittest, falso positivo que o próprio Engine marca `UNKNOWN_DYNAMIC`;
  - a tabela "duplicada" de `ci_evidence.py` já existia e só mudou de impressão digital porque ganhou um caminho; o teste mantém a própria lista de propósito, como oráculo independente;
  - três funções acima do limiar de complexidade (`_marker_replaces_a_word` com 23 caminhos, `_package_report` com 22, `main` da conferência no Word com 34) são candidatas a refatoração, não defeitos. Vão para o backlog.
- **Derivanta Framework** (`acb8481`), checklist de release. Nenhuma dependência, lockfile ou workflow de CI mudou na rodada. Os caminhos negativos foram exercitados, e a revisão independente é o juiz de outro fornecedor acima. Reverter é trivial: `main` intocada, sem tag.

Nenhum defeito encontrado; nada foi encaminhado upstream. Os relatórios brutos têm caminhos locais e ficam fora do Git; aqui só entram agregados.

## Qualidade editorial (VN12-02)

### V011-GAP-36: grafia de palavra modal corrigida

Hipótese única fixada no CP0 e adotada. Um marcador modal novo que **substitui no lugar** exatamente uma palavra da fonte, que não é ela própria um marcador, vira pergunta (`major`, `review_required`) e deixa de ser falha. P21 ("concerteza" → "com certeza") sai de `fail` para `review_required`. Continuam falha:

- marcador inserido;
- marcador retirado;
- um marcador trocado por outro (necessidade, negação);
- o mesmo marcador numa frase nova;
- substituição ao lado de uma inserção.

O caso `mod-006` não muda. Custo declarado: palavra comum trocada por modal ("vai" → "deve") vira pergunta em vez de falha, nunca verde.

Mutação: 3 de 5 mutantes mortos. Os dois sobreviventes são equivalentes, como o código mostra. "Aceitar retirada também" não muda nada, porque `gained == delta` já exige ganho líquido. "Qualquer categoria" também não, porque os rótulos de negação nunca casam com a regra de substituição.

### Quebra de linha dentro do parágrafo

Achado da medição R9: a primeira versão da rodada piorou os falsos alarmes benignos de 1 para 3. Causa: uma quebra de linha simples contava como início de frase para o contexto de homógrafos, então o texto rearranjado em linhas ganhava leitura de necessidade ou de atribuição. Correção (`77b1758`): só ".!?" ou linha em branco iniciam frase. A invariância a quebra de linha tem testes metamórficos (`evals/test_v012_wrap_invariance.py`).

### R9 no corpus real local (427 textos públicos, fora do repositório; só ids e agregados)

| Medida | v0.10.5 (`52395e1`) | primeira candidata | final (código de `77b1758` = `a6c90fc`) |
|---|---|---|---|
| desfechos metamórficos corretos | 1.624/1.632 | 1.623/1.632 | 1.625/1.632 |
| mudança de sentido sem sinal | 7 | 6 | 6 |
| falsos alarmes benignos | 1 | 3 | 1 |
| itens com `ERROR_CONFIRMED` | 2 (`ft-0074`, `ft-0361`; os dois são falsos alarmes) | 1 | 1 (`ft-0361`) |
| planos `edit` | 18 | 17 | 17 |

A execução da v0.10.5 reproduz os números publicados do R9. Os 6 casos sem sinal restantes são 3 negações retiradas, 2 frases apagadas e 1 número trocado. Ficam registrados como limite. Não houve ajuste de lista para eles.

### V011-GAP-34

Continua OPEN. Uma nova campanha pediria um juiz de outro fornecedor e um conjunto novo, e nenhum dos dois está disponível. O bloco rejeitado na v0.11 não foi reintroduzido.

## SKILL.md (VN12-05)

A Skill agora tem um fluxo detalhado só (o mínimo repetia o detalhado) e uma seção sobre ler e revisar Word e PDF. Passou de 2.737 para 2.862 palavras. O contrato da Skill passou a conferir flags de subcomandos aninhados, com controle negativo (`--bogus` falha).

## Registros e erratas

- **Disponibilidade do Codex.** A versão desta qualificação em `e20e55f` dizia que não havia juiz de outro fornecedor nesta máquina. Estava errado: a verificação só procurou `codex` no PATH, e o CLI vem com a extensão do VS Code, com login ativo. O mesmo erro está em [`PLAN.md`](PLAN.md) (Q03 `NOT_RUN` no CP0), que fica congelado e não foi editado. Isso foi corrigido no fechamento, e Q03 e Q10 foram executados.

- `763adb3` (CP0), sozinho, não passa no validador de documentação: o link para este arquivo era quebrado. A correção está em `88c1ac4`. O fato fica registrado, e o histórico não foi reescrito.
- A primeira execução do `qualify` foi descartada: `signals.py` foi editado durante a execução. Só contam a suíte e o `qualify` em `a6c90fc`, rodados numa worktree limpa sem edição concorrente.
- Intake seletivo: o ajuste de privacidade de `0259dab` entrou (`ac4eb87`). A reescrita do `privacy_gate` foi rejeitada, porque conflita com o gate da v0.11 e tem uma faixa de caracteres mal codificada, e foi para o backlog.

## Limitações conhecidas

- A cópia DOCX não sai com revisões controladas: ela leva as edições e um diff. Revisões, comentários e notas que já existiam são mantidos, nunca aceitos nem rejeitados. Texto em cabeçalho, rodapé, notas e comentários é relatado como não lido.
- PDF: sem OCR, sem caixas de palavra, sem edição de layout. `visual_complete` nunca é verdadeiro.
- `ft-0361` continua como falso alarme `ERROR_CONFIRMED`. Seis mudanças de sentido seguem sem sinal no R9.
- VN12-06/07/08 (templates, voz, Observatory) ficaram DEFERRED, com destino em [`TRACEABILITY.md`](TRACEABILITY.md).
- A conferência no Word é Windows/Word 16, n = 1 documento sintético.
- Backlog não bloqueante: reduzir a complexidade de `_marker_replaces_a_word` e `_package_report`, apontada pelo Engine.

# Qualificação da v0.12.0

> VN12-CP6/CP7, 14/12/2026. Revisão qualificada: **`a6c90fc`** (árvore limpa; pacote `0.12.0rc1`). Critérios congelados em [`PLAN.md`](PLAN.md) antes de qualquer mudança de comportamento: Q01–Q13 herdados da v0.11 sem alteração, D1–D6 acrescidos. Estados por ID em [`TRACEABILITY.md`](TRACEABILITY.md).

## Decisão

**`0.12.0rc1`, release candidate, não estável.** A regra congelada pede a regra da v0.11 satisfeita **e** D1–D6 PASS. D1–D6 passam; a regra da v0.11 não: Q03 e Q10 estão `NOT_RUN` (não há juiz de outro fornecedor nesta máquina), Q05 espera decisão do mantenedor sobre o histórico publicado, e revisão humana cega e holdout independente dependem de pessoas reais. Nada foi publicado: sem push, PR, CI remoto, merge, tag, release ou PyPI até autorização explícita.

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
| Q03 | NOT_RUN | campanha B0/B3/B4/B5 × 3 com juiz cego de outro fornecedor: o juiz não está disponível nesta máquina; o protocolo não foi trocado por um mais fácil. As 277 saídas da v0.11 também não estão nesta máquina, então o replay ficou `NOT_RUN` |
| Q04 | PASS | conjunto congelado de diagnóstico verde na suíte; R9 no corpus real local (tabela abaixo): falsos alarmes não pioram em relação à v0.10.5 (1 → 1), `ERROR_CONFIRMED` 2 → 1. O item restante (`ft-0361`) é um dos dois falsos alarmes já existentes na v0.10.5 e continua aberto |
| Q05 | PARTIAL | testes do contrato privado verdes; `privacy_gate --base origin/main` com a lista de termos privados: PASS nos 10 commits da rodada. `--tree` mostra só as fixtures sintéticas já conhecidas (credenciais FAKE, e-mails de exemplo, nomes de usuário inventados); nenhum termo privado em nenhum dos 969 arquivos. A decisão sobre a exposição histórica (V011-GAP-28) continua com o mantenedor |
| Q06 | PARTIAL | Claude Code 2.1.317, modelo haiku, n = 1, Skill instalada fora do checkout (SKILL.md idêntico ao de `eb3686a`), pedido sem citar a Skill: ativação espontânea, `compare` rodado, `review_required` relatado com honestidade, quatro erros de escrita corrigidos no registro do texto; `plan` e o relatório HTML pulados; US$ 0,0077 e 15,5 s. Codex não está instalado: `NOT_RUN`. Sem non-trigger nem coexistência nesta rodada |
| Q07 | NOT_RUN | piloto de voz adiado (VN12-07 DEFERRED) |
| Q08 | PASS | D1–D3 acima; render no Word observado |
| Q09 | PASS | `evals/test_v011_detector_isolation.py` verde na suíte (nenhum módulo do produto refere os detectores; `compare` e `rewrite` num interpretador novo não os carregam); nada live |
| Q10 | NOT_RUN | juiz de outro fornecedor indisponível; revisão humana cega depende de pessoas reais |
| Q11 | NOT_RUN | Assertiva e Derivanta não foram executados sobre esta revisão |
| Q12 | PASS | suíte completa em `a6c90fc`: 1.561 testes, 3 pulados, 753 subtestes, 0 falhas; `validate_package` PASS; sdist → wheel → venv → smoke PASS (`qualify`); mutação dirigida (documentos 9/9; GAP-36 abaixo); `compare` em 17.600 palavras **1,003×** a v0.10.5 em CPU (1,017× em tempo de parede), mínimo de 5 rodadas intercaladas × 3 chamadas, mesmo documento do teste `test_v08_compare_perf` |
| Q13 | PASS | esta decisão, por SHA, com limitações explícitas; nenhuma publicação sem autorização |

`qualify --scope release --offline` em `a6c90fc` (árvore limpa): todos os gates locais PASS. Veredito `INCOMPLETE` (código 3) só por `review:pty` (roda só no CI Linux), `holdout:independent` e `review:blind-human` `NOT_RUN`, e `ci:github-actions` `INCONCLUSIVE` (offline; CI remoto não autorizado ainda).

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

- `763adb3` (CP0), sozinho, não passa no validador de documentação: o link para este arquivo era quebrado. A correção está em `88c1ac4`. O fato fica registrado, e o histórico não foi reescrito.
- A primeira execução do `qualify` foi descartada: `signals.py` foi editado durante a execução. Só contam a suíte e o `qualify` em `a6c90fc`, rodados numa worktree limpa sem edição concorrente.
- Intake seletivo: o ajuste de privacidade de `0259dab` entrou (`ac4eb87`). A reescrita do `privacy_gate` foi rejeitada, porque conflita com o gate da v0.11 e tem uma faixa de caracteres mal codificada, e foi para o backlog.

## Limitações conhecidas

- A cópia DOCX não sai com revisões controladas: ela leva as edições e um diff. Revisões, comentários e notas que já existiam são mantidos, nunca aceitos nem rejeitados. Texto em cabeçalho, rodapé, notas e comentários é relatado como não lido.
- PDF: sem OCR, sem caixas de palavra, sem edição de layout. `visual_complete` nunca é verdadeiro.
- `ft-0361` continua como falso alarme `ERROR_CONFIRMED`. Seis mudanças de sentido seguem sem sinal no R9.
- VN12-06/07/08 (templates, voz, Observatory) ficaram DEFERRED, com destino em [`TRACEABILITY.md`](TRACEABILITY.md).
- A conferência no Word é Windows/Word 16, n = 1 documento sintético. A sessão de host é n = 1.

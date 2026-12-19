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

## Achados de sensibilidade do gate (registrados, não corrigidos)

`compare` dá `no_deterministic_issues` para "Depois ele pediu…" → "Antes ele pediu…" (ordem temporal invertida) e para "o preço estava alto" → "o prazo estava longo" (conteúdo trocado). Não contradiz o contrato (`no_deterministic_issues` nunca é equivalência; no engine vai ao juiz), mas é lacuna do ledger de conteúdo (CP2.4). Destino: backlog P1, com pares mínimos e controles antes de qualquer regra nova.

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

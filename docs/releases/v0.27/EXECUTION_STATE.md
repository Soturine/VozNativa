# v0.27: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v027-broken-quotes`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.26](../v0.26/EXECUTION_STATE.md#encerramento-24122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, no máximo duas tentativas por hipótese; uma terceira na T3a, autorizada pelo mantenedor. Aberta a pedido do mantenedor em 24/12/2026 ("pode abrir a v0.27 começando pelas citações que atravessam parágrafos") |
| Base | `main` `57a53c3` (tag `v0.26.0rc1` em `1720113`; depois dela, só o registro do encerramento) |
| Branch | `evolution/v027-broken-quotes` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; apagar a branch e as worktrees desta rodada |
| Autorizado durante a rodada | tag `v0.27.0rc1`, pre-release e as versões seguintes sem nova pergunta ("pode fazer tag e release tbm, e vai fazendo todas as versoes proximas de forma autonoma"); publicação da página no GitHub Pages |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Critério de entrada

O da v0.22: três ou mais falsos alarmes, correção automática que estraga texto certo ou furo de fidelidade.

| Padrão | Decisão |
|---|---|
| citação que atravessa parágrafos: nenhuma das 12 já lidas é protegida | entra (T3b): furo de fidelidade |
| citação que abre com um sinal e fecha com outro: nenhuma das 113 já lidas é protegida | entra (T3a): furo de fidelidade, dez vezes mais comum, e sem ela a T3b criaria citações falsas |
| trecho estrangeiro no meio de uma frase em português, sem aspas | não entra: nenhum dano em texto publicado |

Um dos conjuntos de conferência foi trocado antes de qualquer medida: [PLAN_2.md](PLAN_2.md).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | décimo quarto conjunto, por regra antes de qualquer texto, com dois estratos dirigidos | DONE | manifestos e rótulos em `evals/v027/` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3a | P0 | aspas misturadas | DONE | reprovada na primeira conferência; terceira tentativa em `56f2996`, aprovada ([AUDIT](AUDIT.md)) |
| T3b | P0 | citação entre parágrafos | REPROVADA | `530fc30`; critério 3 não cumprido; retirada em `8ee2619` |
| T4 | P0 | leitura das citações quebradas e conferência: código congelado contra o novo, uma vez | DONE | duas: a primeira em "Conferência", a da terceira tentativa no [AUDIT](AUDIT.md) |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| E1 | P0 | qualificação final, CI manual e merge | DONE | PR #32 → `main` `5156135`; CI manual #153 (8/8, `041638f`); tag `v0.27.0rc1` e pre-release |

## Encerramento (24/12/2026)

Trabalho encerrado e integrado. Resultado: candidata `0.27.0rc1`, não a 1.0 estável.

| Item | Estado |
|---|---|
| Merge | PR #32 → `main` `5156135`; a diferença para a cabeça conferida pela CI manual #153 (8/8, `041638f`) está só em caminhos de evidência |
| Tag e release | tag anotada `v0.27.0rc1` em `5156135`, autorizada pelo mantenedor; [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.27.0rc1); Latest continua `v0.10.0`; sem PyPI |
| Página | [soturine.github.io/VozNativa](https://soturine.github.io/VozNativa/), publicada pelo workflow `Pages`, só com disparo manual; endereço no About |
| Branches e PRs | branch da rodada apagada (remota e local); as três worktrees da rodada removidas; nenhum PR aberto |
| Conjuntos | todos os desta rodada passam a ser desenvolvimento; uma próxima conferência precisa de conjunto novo |
| Próxima rodada | autorizada sem nova pergunta; começa pela pendência 2 |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas e separam a candidata da 1.0. O pacote está pronto em [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md); falta escolher quem responde e enviar.
2. **Citação que atravessa parágrafos:** nenhuma é protegida. A regra testada protegia 45 de 52; falta reconhecer a aspa esquecida.
3. **Um sinal solto entre espaços** ou uma frase colada sem a aspa que fecha: o trecho pode não ser lido como citação.
4. **Trecho estrangeiro no meio de uma frase em português**, sem aspas: um erro posto nele ainda é corrigido (40 de 56, na v0.25). Nenhum dano em texto publicado.
5. **Correção recusada pela trava derruba as outras** do mesmo texto: visto só com erro injetado em data.
6. **Outros padrões registrados** e **herdados sem mudança**: os itens 5 e 6 da [v0.26](../v0.26/EXECUTION_STATE.md#encerramento-24122026).

## Conferência

Rodada uma vez em `news-fifteenth` e `mixed-quotes`, código congelado (`9a81369`) contra o novo (`530fc30`).

| Critério | Resultado |
|---|---|
| 1. misturadas, 95% por tipo | cumprido: palavra apagada 7 → 73 de 74; protegidas 0 → 76 de 77 |
| 4. controles | cumprido nos dois conjuntos; alerta falso depois da citação 5 → 0 de 43 |
| 5. citações comuns | **não cumprido**: palavra apagada em citação curta 45 → 43 de 45 (`mq-0044`, `mq-0050`), as duas legítimas |
| 6. R9 | cumprido: 861 linhas, nenhuma perdida |
| 7. ganhos da v0.25 | **não cumprido**: com um erro posto nela, o PROOFREAD altera a citação em 2 de 42 casos (antes 0) |
| 2 e 3. entre parágrafos | não medidos |

**Causa.** Aspas retas dentro de aspas retas (`"As crianças sob um "nível crítico", que é o cinco", disse`). Lida sinal a sinal, a aspa interna toma o lugar da externa e só o trecho interno fica protegido. O código antigo protegia pedaços da citação de fora por acidente do pareamento. O caso já era conhecido do desenvolvimento (`n8-0104`, `news-0050`) e foi subestimado: lá não apareceu a alteração pelo PROOFREAD.

**O que o plano manda.** A parte que causou a falha fica fora, sem ajuste depois da conferência, e as duas tentativas da T3a já foram usadas. A T3b depende dela, então também não entra. A conferência do `cross-quotes` foi parada antes de gravar qualquer resultado: o conjunto continua inédito.

**Decisão do mantenedor (24/12/2026):** terceira tentativa autorizada. Plano em [PLAN_3.md](PLAN_3.md); `mixed-quotes` e `news-fifteenth` viram desenvolvimento.

## Log

- 24/12/2026: T0. Rodada aberta a partir de `main` `57a53c3`, a pedido do mantenedor.
- 24/12/2026: T3a e T3b implementadas; página e README novos (`d7789a1`); conferência reprova a T3a nos critérios 5 e 7.
- 24/12/2026: página e README publicados pela PR #31 (`820b13a`), a pedido do mantenedor, e trazidos de volta para esta branch.
- 24/12/2026: T3a, terceira tentativa em `56f2996`. Um acerto no desenvolvimento, registrado no [PLAN_3](PLAN_3.md) antes de qualquer conjunto novo ser listado.
- 24/12/2026: T4. Conferência única nos cinco conjuntos novos. A T3a cumpre todos os critérios; a T3b falha no 3 e é retirada em `8ee2619`. O código que restou foi medido de novo nos cinco.
- 24/12/2026: a qualificação local reprovou o pacote: três testes cobravam arquivos de `voznativa/`, que a suíte contra o wheel não tem. A CI #152 foi cancelada, os testes foram ajustados (`041638f`) e o pacote passou.
- 24/12/2026: CI manual #153 em `041638f`, 8/8; registrada em `evals/qualification/external.json`. PR #32.
- 24/12/2026: merge `5156135` (PR #32); tag `v0.27.0rc1` e pre-release publicadas; página atualizada; branch e worktrees removidas; seção "Encerramento" registrada.

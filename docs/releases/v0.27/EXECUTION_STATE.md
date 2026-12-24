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
| Mandato | encerramento finito, no máximo duas tentativas por hipótese. Aberta a pedido do mantenedor em 24/12/2026 ("pode abrir a v0.27 começando pelas citações que atravessam parágrafos") |
| Base | `main` `57a53c3` (tag `v0.26.0rc1` em `1720113`; depois dela, só o registro do encerramento) |
| Branch | `evolution/v027-broken-quotes` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; apagar a branch e as worktrees desta rodada |
| Depende de confirmação | tag `v0.27.0rc1` e pre-release |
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
| T1 | P0 | décimo quarto conjunto, por regra antes de qualquer texto, com dois estratos dirigidos | IN_PROGRESS | `news-fifteenth`, `mixed-quotes`, `cross-quotes` prontos; `science-2023b` em coleta (comando `science2`) |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3a | P0 | aspas misturadas | **REPROVADA na conferência** | `d4e36f8`; ver "Conferência" |
| T3b | P0 | citação entre parágrafos | IMPLEMENTED, sem conferência | `530fc30`; depende da T3a |
| T4 | P0 | leitura das citações quebradas e conferência: código congelado contra o novo, uma vez | INTERROMPIDA | ver "Conferência" |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| E1 | P0 | qualificação final, CI manual e merge | READY | — |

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

**Decisão pendente do mantenedor:** (a) autorizar uma terceira tentativa, com `mixed-quotes` e `news-fifteenth` virando desenvolvimento e conjuntos novos no lugar deles; ou (b) reverter `d4e36f8` e `530fc30` e fechar a rodada só com a página e o README. O exemplo de citação da página usa aspas misturadas e muda no caso (b).

## Log

- 24/12/2026: T0. Rodada aberta a partir de `main` `57a53c3`, a pedido do mantenedor.
- 24/12/2026: T3a e T3b implementadas; página e README novos (`d7789a1`); conferência reprova a T3a nos critérios 5 e 7.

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
| T1 | P0 | décimo quarto conjunto, por regra antes de qualquer texto, com dois estratos dirigidos | READY | `scripts/v027_build_conference_corpora.py` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3a | P0 | aspas misturadas | READY | — |
| T3b | P0 | citação entre parágrafos | READY | — |
| T4 | P0 | leitura das citações quebradas e conferência: código congelado contra o novo, uma vez | READY | — |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| E1 | P0 | qualificação final, CI manual e merge | READY | — |

## Log

- 24/12/2026: T0. Rodada aberta a partir de `main` `57a53c3`, a pedido do mantenedor.

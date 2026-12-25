# v0.31: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v031-doubled-words`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.30](../v0.30/EXECUTION_STATE.md#encerramento-25122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, no máximo duas tentativas. Aberta em 25/12/2026 sob a autorização do mantenedor para as versões seguintes ("vai fazendo todas as versoes proximas de forma autonoma, sem me perguntar, dando merge e tals") |
| Base | `main` `877c6c7`; em `voznativa/`, o código da `0.29.0rc1` |
| Branch | `evolution/v031-doubled-words` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; tag `v0.31.0rc1` e pre-release; publicar a página; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Critério de entrada

O da v0.22: três ou mais falsos alarmes, correção automática que estraga texto certo ou furo de fidelidade.

| Padrão | Decisão |
|---|---|
| palavra repetida que é do texto, apagada pelo PROOFREAD | entra (T3): 393 de 1.184 correções em texto publicado; a regra da v0.30 foi reprovada |

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | leitura completa do desenvolvimento e fontes novas, por regra | DONE | `scripts/experiments/v031_doubled.py` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3 | P0 | repetição que é do texto não é corrigida sozinha | REPROVADA | duas tentativas, `1d8f2e8` e `c324d11` ([PLAN_2.md](PLAN_2.md)); retirada em `7e811a8` ([AUDIT](AUDIT.md)) |
| T4 | P0 | leitura das correções e conferência: código congelado contra o novo, uma vez por metade | DONE | 2.916 correções lidas em `2b5cda7` e `5c36a33`; critérios 1, 2 e 3 reprovados nas duas |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| E1 | P0 | qualificação final, CI manual e merge; sem tag, porque o código é o da `0.29.0rc1` | DONE | ver "Encerramento" |

## Encerramento (25/12/2026)

Trabalho encerrado e integrado, **sem versão nova**: as duas tentativas foram reprovadas e o produto é o da `0.29.0rc1`.

| Item | Estado |
|---|---|
| Merge | PR #36 → `main` `75d7a67`; a diferença para a cabeça conferida pela CI manual #157 (8/8, `45c3d68`) está só em caminhos de evidência |
| Tag e release | nenhuma; a pre-release mais nova continua `v0.29.0rc1` e a Latest, `v0.10.0` |
| Página | sem mudança |
| Branches e PRs | branch da rodada apagada (remota e local); as três worktrees removidas; nenhum PR aberto |
| Conjuntos | as duas metades e as quatro fontes extras passam a ser desenvolvimento |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas e separam a candidata da 1.0. O pacote está pronto em [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md).
2. **Palavra repetida que é do texto, apagada pelo PROOFREAD:** não volta por reconhecimento de exceções. Aguarda a decisão do mantenedor descrita na [auditoria](AUDIT.md#decisão-que-cabe-ao-mantenedor).
3. **Trecho estrangeiro no meio de uma frase em português, sem aspas:** só aparece com erro injetado.
4. **`compare` na citação que atravessa parágrafos:** reprovado duas vezes na v0.28.
5. **As demais** do "Encerramento" da [v0.29](../v0.29/EXECUTION_STATE.md#encerramento-25122026), sem mudança.

## Log

- 25/12/2026: T0. Rodada aberta a partir de `main` `877c6c7`.
- 25/12/2026: T1. As 898 correções que a regra da v0.30 mantinha no desenvolvimento lidas: 51 são do texto, não 12.
- 25/12/2026: T3, primeira tentativa. No desenvolvimento, por site (poupadas, deslizes mantidos, correções que estragam): Wikipédia 98,3%, 98,3%, 0,7%; Wikinotícias 87,5%, 99,0%, 0,3%; Wikisource 94,0%, 80,5%, 13,0%. Suíte: 2.043 passam, 3 pulados.
- 25/12/2026: T4, metade `first`, **reprovada**: 442 de 499 repetições do texto poupadas (88,6%), 974 de 1.006 deslizes mantidos (96,8%), 57 de 1.031 correções ainda estragam (5,5%). Critérios 4 e 5 passaram.
- 25/12/2026: T3, segunda tentativa, congelada com o [PLAN_2.md](PLAN_2.md). Mais 4.409 correções lidas em fontes fora da conferência. Suíte: 2.043 passam, 3 pulados.
- 25/12/2026: T4, metade `second`, **reprovada**: 406 de 456 repetições do texto poupadas (89,0%), 922 de 955 deslizes mantidos (96,5%), 50 de 972 correções ainda estragam (5,1%). Era a última tentativa; a regra sai em `7e811a8`, sem ajuste. Critério 5 NOT_RUN: interrompido depois da decisão.
- 25/12/2026: portão de privacidade: um achado, um endereço de e-mail fictício escrito para um teste desta rodada e já removido com ele; aceito com `--allow`.
- 25/12/2026: CI manual #157 em `45c3d68`, 8/8. Suíte local: 2.039 passam, 3 pulados.
- 25/12/2026: merge `75d7a67` (PR #36); branch e worktrees removidas; seção "Encerramento" registrada.

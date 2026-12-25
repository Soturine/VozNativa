# v0.33: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v033-old-spelling`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.32](../v0.32/EXECUTION_STATE.md#encerramento-25122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, no máximo duas tentativas. Aberta em 25/12/2026 sob a autorização do mantenedor para as versões seguintes ("vai fazendo todas as versoes proximas de forma autonoma, sem me perguntar, dando merge e tals") |
| Base | `main` `54a86a1`; em `voznativa/`, o código da `0.29.0rc1` |
| Branch | `evolution/v033-old-spelling` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; tag `v0.33.0rc1` e pre-release; publicar a página; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Critério de entrada

O da v0.22: três ou mais falsos alarmes, correção automática que estraga texto certo ou furo de fidelidade.

| Padrão | Decisão |
|---|---|
| plural certo de "fazer" e "haver" passado ao singular pelo PROOFREAD | entra (T3): 141 de 624 correções em texto publicado, com registro formal |
| palavra repetida que é do texto | não entra: aguarda a decisão do mantenedor ([v0.31](../v0.31/AUDIT.md#decisão-que-cabe-ao-mantenedor)) |

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | fontes novas e instrumento | DONE | `scripts/experiments/v033_old_spelling.py` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3 | P0 | "fazer" e "haver": o plural certo não é corrigido sozinho; em texto de grafia antiga, "haver" só é sugerido | DONE | `928df4c`, na primeira tentativa; `evals/test_v033_old_spelling.py` |
| T4 | P0 | leitura das correções e conferência: código congelado contra o novo, uma vez | DONE | todos os critérios cumpridos ([AUDIT](AUDIT.md)) |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| E1 | P0 | qualificação final, CI manual, merge e, se passar, tag, pre-release e página | DONE | ver "Encerramento" |

## Encerramento (25/12/2026)

Trabalho encerrado, integrado e publicado como **`0.33.0rc1`**.

| Item | Estado |
|---|---|
| Merge | PR #38 → `main` `0a88166`; a diferença para a cabeça conferida pela CI manual #159 (8/8, `b42d64c`) está só em caminhos de evidência |
| Tag e release | `v0.33.0rc1` em `0a88166`, pre-release; a Latest continua `v0.10.0` |
| Página | republicada e conferida: mostra `0.33.0rc1` |
| Branches e PRs | branch da rodada apagada (remota e local); as duas worktrees removidas; nenhum PR aberto |
| Conjuntos | as 354 correções lidas passam a ser desenvolvimento |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas e separam a candidata da 1.0. O pacote está pronto em [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md).
2. **Palavra repetida que é do texto:** aguarda a decisão do mantenedor descrita na [auditoria da v0.31](../v0.31/AUDIT.md#decisão-que-cabe-ao-mantenedor).
3. **"Haver" em texto antigo com grafia atualizada:** não há sinal; continua corrigido sozinho com registro formal.
4. **Trecho estrangeiro no meio de uma frase em português, sem aspas:** só aparece com erro injetado.
5. **`compare` na citação que atravessa parágrafos:** reprovado duas vezes na v0.28.
6. **As demais** do "Encerramento" da [v0.29](../v0.29/EXECUTION_STATE.md#encerramento-25122026), sem mudança.

## Log

- 25/12/2026: T0. Rodada aberta a partir de `main` `54a86a1`.
- 25/12/2026: T3, primeira tentativa, congelada antes de abrir as fontes da conferência; 51 casos de teste falham no código congelado. Suíte: 2.047 passam, 3 pulados. No desenvolvimento, "haver" em texto atual: 7 de 7 poupados, 341 de 346 deslizes ainda corrigidos; em texto antigo: 83 de 87 poupados, 104 de 110 deslizes ainda apontados, 31 deles agora como sugestão.
- 25/12/2026: T4, leitura: 354 correções do código congelado (250 da Wikipédia, 104 de 642 livros), 79 estragam um plural certo (12 e 67). Rótulos registrados antes de rodar o código novo nelas. O critério 8 já foi medido e está cumprido: nenhum tipo de erro mudou nos dez conjuntos, R9 com 4.687 linhas iguais.
- 25/12/2026: T4, conferência única, todos os critérios cumpridos. Texto atual: 12 de 12 plurais certos poupados, 233 de 238 deslizes ainda corrigidos. Texto antigo: 66 de 67 poupados, 32 de 37 deslizes ainda apontados. A T3 entra na versão.
- 25/12/2026: CI manual #159 em `b42d64c`, 8/8. Suíte local: 2.047 passam, 3 pulados. Qualificação local com o pacote: tudo `PASS`, menos `review:pty`, `NOT_RUN` no Windows.
- 25/12/2026: merge `0a88166` (PR #38), tag `v0.33.0rc1`, pre-release e página; seção "Encerramento" registrada.

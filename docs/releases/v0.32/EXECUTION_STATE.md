# v0.32: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v032-impersonal-verbs`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.31](../v0.31/EXECUTION_STATE.md#encerramento-25122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, no máximo duas tentativas. Aberta em 25/12/2026 sob a autorização do mantenedor para as versões seguintes ("vai fazendo todas as versoes proximas de forma autonoma, sem me perguntar, dando merge e tals") |
| Base | `main` `e885a8e`; em `voznativa/`, o código da `0.29.0rc1` |
| Branch | `evolution/v032-impersonal-verbs` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; tag `v0.32.0rc1` e pre-release; publicar a página; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Critério de entrada

O da v0.22: três ou mais falsos alarmes, correção automática que estraga texto certo ou furo de fidelidade.

| Padrão | Decisão |
|---|---|
| plural certo de "fazer" e "haver" passado ao singular pelo PROOFREAD | entra (T3): 33 de 196 correções em texto publicado, com registro formal |
| palavra repetida que é do texto | não entra: aguarda a decisão do mantenedor ([v0.31](../v0.31/AUDIT.md#decisão-que-cabe-ao-mantenedor)) |

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | varredura das correções automáticas em texto publicado e instrumento | DONE | `scripts/experiments/v032_impersonal.py` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3 | P0 | "fazer" e "haver": o plural certo não é corrigido sozinho | REPROVADA | duas tentativas, `3b15fad` e `4cb9a9b` ([PLAN_2.md](PLAN_2.md)); retirada em `1b00796` ([AUDIT](AUDIT.md)) |
| T4 | P0 | leitura das correções e conferência: código congelado contra o novo, uma vez | DONE | 428 correções lidas em `3a923ef` e `e063f10`; critérios 2 e 4 reprovados nas duas, 3 na segunda |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| E1 | P0 | qualificação final, CI manual e merge; sem tag, porque o código é o da `0.29.0rc1` | DONE | ver "Encerramento" |

## Encerramento (25/12/2026)

Trabalho encerrado e integrado, **sem versão nova**: as duas tentativas foram reprovadas e o produto é o da `0.29.0rc1`.

| Item | Estado |
|---|---|
| Merge | PR #37 → `main` `ad6fe01`; a diferença para a cabeça conferida pela CI manual #158 (8/8, `1d20c8b`) está só em caminhos de evidência |
| Tag e release | nenhuma; a pre-release mais nova continua `v0.29.0rc1` e a Latest, `v0.10.0` |
| Página | sem mudança |
| Branches e PRs | branch da rodada apagada (remota e local); as três worktrees removidas; nenhum PR da rodada aberto |
| Conjuntos | as duas metades e as três fontes da segunda conferência passam a ser desenvolvimento |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas e separam a candidata da 1.0. O pacote está pronto em [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md).
2. **Plural certo de "fazer" e "haver":** em texto atual a segunda regra acertou; em texto de grafia antiga, não. Só volta com outra pergunta, a de não corrigir "haver" sozinho em texto antigo, e com fontes novas.
3. **Palavra repetida que é do texto:** aguarda a decisão do mantenedor descrita na [auditoria da v0.31](../v0.31/AUDIT.md#decisão-que-cabe-ao-mantenedor).
4. **Trecho estrangeiro no meio de uma frase em português, sem aspas:** só aparece com erro injetado.
5. **`compare` na citação que atravessa parágrafos:** reprovado duas vezes na v0.28.
6. **As demais** do "Encerramento" da [v0.29](../v0.29/EXECUTION_STATE.md#encerramento-25122026), sem mudança.

## Log

- 25/12/2026: T0. Rodada aberta a partir de `main` `e885a8e`. O alvo herdado (trecho estrangeiro) foi trocado depois da varredura do T1: ele só aparece com erro injetado, e este aparece em texto publicado.
- 25/12/2026: T3, primeira tentativa, em `3b15fad`; 31 casos de teste falham no código congelado. Suíte: 2.043 passam, 3 pulados.
- 25/12/2026: T4, metade `conf`, **reprovada**: 196 correções lidas em `3a923ef`, 42 estragam plural certo. "Fazer": 13 de 13 poupados. "Haver": 6 de 29 (mínimo 35%); 23 de 176 correções ainda estragam (máximo 8%).
- 25/12/2026: T3, segunda tentativa, congelada com o [PLAN_2.md](PLAN_2.md).
- 25/12/2026: T4, segunda conferência, **reprovada**: 232 correções lidas em `e063f10`, 66 estragam plural certo. "Haver": 30 de 52 poupados (mínimo 60%); deslizes 156 de 166 (mínimo 95%); 22 de 178 ainda estragam (máximo 8%). Todo o dano restante está nas páginas digitalizadas de texto antigo. A regra sai em `1b00796`. Critério 6 NOT_RUN.
- 25/12/2026: CI manual #158 em `1d20c8b`, 8/8. Suíte local: 2.040 passam, 3 pulados.
- 25/12/2026: merge `ad6fe01` (PR #37); branch e worktrees removidas; seção "Encerramento" registrada.

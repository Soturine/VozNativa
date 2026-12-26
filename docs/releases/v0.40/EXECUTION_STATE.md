# v0.40: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.40`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do registro da [v0.39](../v0.39/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | do mantenedor, em 26/12/2026: adotar a regra de plural da v0.38 (D1) e abrir a v0.40 |
| Alvo | a regra de plural; texto em grafia antiga, onde a sessão real da v0.39 mostrou que nem o modelo nem o leitor distinguiam grafia de época e engano |
| Base | `main` `d61d201`, produto `0.39.0rc1` |
| Branch | `evolution/v0.40` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar a branch e as worktrees desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios. **A D2 não foi adotada** |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| P1 | P1 | regra de plural de `cf7188b` | DONE (decisão do mantenedor) | [AUDIT da v0.38](../v0.38/AUDIT.md#decisão-que-cabe-ao-mantenedor); `evals/test_v038_plural_agreement.py` |
| O1 | P0 | `compare`: a mesma palavra em grafia antiga e nova | READY | [PLAN.md](PLAN.md) |
| O2 | P1 | grafia atestada na época ou engano de digitação | READY | [PLAN.md](PLAN.md) |
| O3 | P1 | Skill: conferir grafia de época antes de corrigir; sessões reais | READY | [PLAN.md](PLAN.md) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da [v0.39](../v0.39/AUDIT.md#decisões-que-cabem-ao-mantenedor) mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | READY | — |

## Log

- 26/12/2026: rodada aberta a partir de `main` `d61d201`. Regra de plural reaplicada sem conflito.
- 26/12/2026: a leitura da carta de 1911 na v0.39 estava errada: "seos" e "abrio" são grafias atestadas (14 e 51 livros). Registro corrigido.

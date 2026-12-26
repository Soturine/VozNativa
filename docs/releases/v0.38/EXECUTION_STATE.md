# v0.38: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v038-plural-agreement`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.37](../v0.37/EXECUTION_STATE.md#encerramento-25122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, no máximo duas tentativas. Aberta em 25/12/2026 a pedido do mantenedor: "pode abrir a v0.38" |
| Base | `main` `832bc1a`; em `voznativa/`, o código da `0.37.0rc1` |
| Branch | `evolution/v038-plural-agreement` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; tag `v0.38.0rc1` e pre-release; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | escolha do alvo pela varredura da v0.37; instrumento com a lista embaralhada depois do sorteio | DONE | [PLAN.md](PLAN.md); `scripts/experiments/v038_plural.py` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3 | P0 | aviso de concordância de plural só para substantivo que perdeu o plural | REPROVOU na T4 | `evals/test_v038_plural_agreement.py` (`d8ea2ac`) |
| T4 | P0 | leitura e conferência: código congelado contra o novo, uma vez | DONE: reprovou em cinco dos seis critérios | `evals/v038/LABELS.json`; [PLAN_2.md](PLAN_2.md#a-primeira-conferência-reprovou) |
| T5 | P0 | segunda e última tentativa: listas tiradas do uso real, páginas `second` | DONE: reprovou no critério 3, por um aviso; a regra saiu | [AUDIT.md](AUDIT.md); regra em `cf7188b`; `evals/v038/LABELS_2.json` |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; a conferência não o substitui |
| E1 | P0 | qualificação final, CI manual, merge e, se passar, tag e pre-release | READY | — |

## Log

- 25/12/2026: T0. Rodada aberta a partir de `main` `832bc1a`.
- 25/12/2026: T1. Na varredura da v0.37, 99 avisos de concordância de plural, cerca de 45 falsos. Desenvolvimento: 1.714 avisos distintos em 50 mil artigos e 50 mil páginas de discussão.
- 25/12/2026: T3 congelada antes de abrir as fontes. Suíte: 2.078 passam, 3 pulados. Os 26 casos novos de silêncio falhavam no código congelado.
- 25/12/2026: T4. 347 avisos lidos às cegas, 9 em dúvida; rótulos registrados em `d5b21d0`, antes da contagem. Reprovou: 71,7% e 55,6% dos falsos somem (limites de 75% e 60%), 95,9% dos certos ficam (97%), 82,1% dos mantidos estão certos (85%), e 15 de 349 deslizes injetados deixam de ser apontados.
- 25/12/2026: T5. Regra refeita com contagens de uso, congelada em `cf7188b` antes de abrir as páginas `second`. 391 avisos lidos às cegas, 16 em dúvida; rótulos em `b3c030d`, antes da contagem. Cinco critérios cumpridos; o 3 deu 96,8% (214 de 221) para um limite de 97%. A regra sai, sem terceira tentativa.

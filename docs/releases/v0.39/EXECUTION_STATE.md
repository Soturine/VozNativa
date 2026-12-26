# v0.39: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/consolidation`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do registro da [v0.38](../v0.38/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | consolidação, recebido do mantenedor em 25/12/2026: qualidade sistêmica e fechamento do roadmap, **sem uma versão nova para cada regra**; várias frentes, um PR, uma CI final |
| Base | `main` `832bc1a`; em `voznativa/`, o código da `0.37.0rc1`. A branch leva também o registro da v0.38 |
| Branch | `evolution/consolidation` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; tag e pre-release se houver mudança de produto conferida; apagar a branch e as worktrees desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios, investigação do Codex |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| C0 | P0 | reconciliação: `main`, branches, PRs, issues, releases, CI | DONE | `main` `832bc1a`, nenhum PR nem issue aberto, CI #163 |
| C1 | P0 | citação entre parágrafos no `compare` | regra congelada; falta a conferência | [PLAN.md](PLAN.md); `evals/test_v039_quotation_across_paragraphs.py` |
| C2 | P0 | privacidade: o que sai em erro, log, relatório e subprocesso | DONE | 18 chamadas da linha de comando com segredos fictícios e falhas provocadas: um vazamento (erro de uso repetia a chave digitada), corrigido; `evals/test_v039_usage_error_secrets.py` |
| C3 | P0 | invariantes por modo: números, unidades, nomes, negação, pontas do texto | regra congelada; falta a conferência | [PLAN_VALUES.md](PLAN_VALUES.md); `evals/test_v039_closed_values.py`; `scripts/experiments/v039_invariants.py` |
| C4 | P1 | inventário das regras do `diagnose`: ação, contexto exigido, acerto medido | DONE | [DIAGNOSE_RULES.md](../../evaluation/DIAGNOSE_RULES.md), conferido por `evals/test_v039_rule_inventory.py` |
| C5 | P1 | pesquisa de ferramentas e benchmark pareado | READY | — |
| C6 | P1 | corpora e atlas: lacunas de 1929 a 1993, DF, conversa | READY | — |
| C7 | P2 | matriz única reconciliada, README, SKILL e docs | READY | — |
| C8 | P2 | instalação limpa, dogfood e ativação | READY | — |
| D1 | — | adotar a regra de plural de `cf7188b` | decisão do mantenedor | [AUDIT da v0.38](../v0.38/AUDIT.md#decisão-que-cabe-ao-mantenedor) |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | READY | — |

## Log

- 25/12/2026: C0. Mandato de consolidação recebido durante a v0.38, que foi concluída antes pelo plano dela.
- 25/12/2026: C1. No desenvolvimento, de 414 citações claras com uma palavra apagada, o código congelado aponta 0 e o novo 413.
- 25/12/2026: C2. O texto do usuário só aparece no próprio texto entregue. Não se promete achar todo segredo: o que não tem marca nem prefixo conhecido passa.
- 25/12/2026: C1. Antes de ler qualquer texto da conferência, a busca de palavras ganhou um teste prévio que não muda resultado (17 s → 7 s em 10 mil palavras com 400 citações). A versão medida é a deste commit.

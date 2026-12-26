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
| C1 | P0 | citação entre parágrafos no `compare` | DONE (passou na primeira) | [PLAN.md](PLAN.md) |
| C2 | P0 | privacidade: o que sai em erro, log, relatório e subprocesso | DONE | 18 chamadas da linha de comando com segredos fictícios e falhas provocadas: um vazamento (erro de uso repetia a chave digitada), corrigido; `evals/test_v039_usage_error_secrets.py` |
| C3 | P0 | invariantes por modo: números, unidades, nomes, negação, pontas do texto | DONE (passou na segunda tentativa) | [PLAN_VALUES.md](PLAN_VALUES.md) |
| C4 | P1 | inventário das regras do `diagnose`: ação, contexto exigido, acerto medido | DONE | [DIAGNOSE_RULES.md](../../evaluation/DIAGNOSE_RULES.md), conferido por `evals/test_v039_rule_inventory.py` |
| C5 | P1 | pesquisa de ferramentas e benchmark pareado | DONE (LanguageTool não adotado) | [BENCHMARK.md](BENCHMARK.md) |
| C6 | P1 | corpora e atlas: lacunas de 1929 a 1993, DF, conversa | DONE (nenhuma fonte utilizável) | [SOURCES.md](SOURCES.md) |
| C7 | P2 | matriz única reconciliada, README, SKILL e docs | DONE | [PROMISE_MATRIX.md](PROMISE_MATRIX.md) |
| C8 | P2 | instalação limpa, sessões reais, pacote de revisão | DONE | [PLAN_LIVE.md](PLAN_LIVE.md), [HUMAN_REVIEW.md](HUMAN_REVIEW.md) |
| C9 | P0 | reescrita fiel que o `compare` reprova | FAILED duas vezes; a mudança saiu | [PLAN_FAITHFUL.md](PLAN_FAITHFUL.md) |
| C10 | P1 | "disse que que há" | DONE (passou na primeira) | [PLAN_QUE.md](PLAN_QUE.md) |
| D1 | — | adotar a regra de plural de `cf7188b` | decisão do mantenedor | [AUDIT da v0.38](../v0.38/AUDIT.md#decisão-que-cabe-ao-mantenedor) |
| D2 | — | adotar o `compare` de `deadd4c`, que salva um terço das reescritas fiéis | decisão do mantenedor | [PLAN_FAITHFUL.md](PLAN_FAITHFUL.md#decisão-que-cabe-ao-mantenedor-d2) |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #164, 8/8; merge `21fdb2f` (PR #43); tag `v0.39.0rc1` |

## Log

- 25/12/2026: C0. Mandato de consolidação recebido durante a v0.38, que foi concluída antes pelo plano dela.
- 25/12/2026: C1. No desenvolvimento, de 414 citações claras com uma palavra apagada, o código congelado aponta 0 e o novo 413.
- 25/12/2026: C2. O texto do usuário só aparece no próprio texto entregue. Não se promete achar todo segredo: o que não tem marca nem prefixo conhecido passa.
- 25/12/2026: C1. Antes de ler qualquer texto da conferência, a busca de palavras ganhou um teste prévio que não muda resultado (17 s → 7 s em 10 mil palavras com 400 citações). A versão medida é a deste commit.
- 25/12/2026: C3 passou na segunda conferência. O R9 achou uma quebra (data cortada pela linha), corrigida com teste.
- 25/12/2026: C9 falhou nas duas tentativas (47 → 29 e 65 → 44; o plano pedia metade). O código voltou, menos dois defeitos de leitura com teste próprio.
- 25/12/2026: C10 saiu do benchmark: 50 de 51 avisos novos certos, 50 de 55 deslizes apontados.
- 25/12/2026: C8. Skill acionada em 8 de 10 pedidos de texto e em 0 de 2 alheios. Um resumo que não encurtava mostrou que o `compare` não recebia o pedido; agora recebe (`--shorten-request`).
- 25/12/2026: o portão de privacidade acusa `token={KEY}` no commit `518d486`: é nome de variável de teste, com valor fictício. A linha atual não tem mais esse formato.
- 25/12/2026: C1. A coleta de `cross-source-3` e `source-random-2` está em curso. Depois dela: ler, gravar os rótulos num commit, medir (`v027_quotes.py`, `v039_prose.py`), decidir pelos critérios do [PLAN.md](PLAN.md).
- 25/12/2026: C1 passou nos seis critérios. Rótulos em `2fdc354`, antes da medida. Palavra apagada apontada em 153 de 153, contra nenhuma no código congelado.
- 26/12/2026: E1. A qualificação reprovou o empacotamento: seis arquivos de teste novos usavam `pytest`, tinham teste solto ou liam o código pela pasta do projeto, e a CI não os rodaria. Convertidos para `unittest`, com os mesmos casos, e uma trava (`evals/test_v039_tests_run_under_unittest.py`). Repetida, passou.
- 26/12/2026: CI manual #164 em `3b9949e`, 8/8. Suíte local: 2.108 testes passam, 3 pulados. Qualificação local: nada reprova; `review:pty` não roda neste ambiente.
- 26/12/2026: merge `21fdb2f` (PR #43), tag `v0.39.0rc1` e pre-release; a página se publicou sozinha; branches e worktrees removidas. Rodada encerrada. Para retomar: decisões D1 e D2, que cabem ao mantenedor; H1 e H2 dependem de pessoas.

# v0.24: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v024-crase`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.23](../v0.23/EXECUTION_STATE.md#encerramento-23122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | o mesmo da v0.23: encerramento finito, no máximo duas tentativas por hipótese. Aberta a pedido explícito do mantenedor em 23/12/2026 ("pode abrir a v0.24 começando pela crase") |
| Base | `main` `fff0189` (tag `v0.23.0rc1` em `6c9074d`; depois dela, só o registro do encerramento) |
| Branch | `evolution/v024-crase` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; apagar a branch e as worktrees desta rodada |
| Falta autorizar | tag `v0.24.0rc1` e pre-release: perguntar ao mantenedor antes |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Critério de entrada

Vale a regra de parada da v0.22: só vira correção o padrão com três ou mais falsos alarmes, a correção automática que estraga texto certo ou o furo de fidelidade.

| Padrão | Casos | Decisão |
|---|---|---|
| "à escolar": a correção automática tira uma crase certa | 1 na conferência da v0.23; reproduzido com "à líder", "à titular", "à militar", "à repórter" e outras (12 de 12 frases sintéticas certas) | entra (T3) |
| "à tomar vacina", "à ser usada": crase errada que passa sem aviso desde a v0.22 | parte dos 347 de 3.522 erros injetados nos textos já lidos | entra (T3): a causa é a mesma |
| "as fdp"; "Ações como estas mantém"; "fizeram um minuto de silêncio"; "por muitos está" | 1 cada, só sugestão | não entram; continuam registrados |

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | décimo primeiro conjunto, por regra antes de qualquer texto: notícias e ciência como antes, mais dois estratos com "à" antes de palavra em -ar/-er/-ir (notícias e discursos), escolhidos pela forma e não por lista | IN_PROGRESS | `scripts/v024_build_conference_corpora.py` |
| T2 | P0 | plano congelado antes da primeira medida | READY | — |
| T3 | P0 | crase antes de palavra em -ar/-er/-ir: separar o verbo do adjetivo e do nome | READY | causa: `_CRASE` toma toda palavra com essas terminações por infinitivo, e a exceção da v0.22 toma por adjetivo toda palavra seguida de feminino |
| T4 | P0 | conferência única: código congelado contra o novo | READY | — |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| H3 | — | herdados sem mudança: B4 condensação; B9 Codex e Gemini; composto sem hífen com substantivo; P3 do planner com uma pista fraca sozinha; fontes licenciadas de conversa, comunidades digitais e regionalidade entre 1889 e 1994 | BLOCKED (medição; hosts; léxico; fonte) | herdado |
| E1 | P0 | qualificação final, CI manual e merge | READY | — |

## Log

- 23/12/2026: T0. Rodada aberta a partir de `main` `fff0189`, a pedido do mantenedor.

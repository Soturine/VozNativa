# Estado de execução e retomada — v0.15 (aberta em 21/12/2026)

> **Documento de retomada (HANDOFF).** Único estado durável desta rodada. Quem continuar: `git fetch origin`, `git switch evolution/v015-diagnosis-conference`, `git status` limpo, ler a "Fila" e retomar o primeiro item `READY`. Não repetir item `DONE`. A rodada parte do "Encerramento" da [v0.14](../v0.14/EXECUTION_STATE.md#encerramento-21122026). Evidência bruta fica fora do Git, conforme a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | o mantenedor abriu a rodada em 21/12/2026 e pediu as próximas rodadas de forma autônoma, sem parar para perguntar; valem as autorizações e proibições do mandato da v0.14 |
| Base | `main` `d6dddd4` (tag `v0.14.0rc1` em `24af006`; depois só documentação) |
| Branch | `evolution/v015-diagnosis-conference` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; candidata (tag anotada + pre-release) se houver mudança de produto qualificada; apagar branches integradas desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios além de issues/PRs rastreadas |
| Disco | 9,1 GB livres depois da limpeza de `%TEMP%` autorizada pelo mantenedor (itens com mais de 24 h; sessão e registros preservados) |

## Estados

Os da [v0.14](../v0.14/EXECUTION_STATE.md#estados). `FRESH_HOLDOUT`: medido num conjunto novo, escolhido por regra mecânica e congelado antes de qualquer leitura, mas escolhido pela própria equipe; não é o holdout independente que a 1.0 pede.

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| F0 | P0 | abertura: fila, caminho de evidência da CI, branch | DONE | este documento; `docs/releases/v0.15/EXECUTION_STATE.md` em `EVIDENCE_PATHS` com teste |
| F1 | P0 | A7, parte 1: conjunto de conferência novo do diagnóstico, congelado antes de testar | READY | corpora novos por regra mecânica (notícias seguintes do mesmo sorteio da 0.13, sem as 120 usadas; discussões do SciELO processadas em 2023); plano em `PLAN_F1_F2.md` commitado antes da primeira medida; erros injetados e sinais em texto publicado, lidos um a um |
| F2 | P0 | A7, parte 2: cautela reescrita de forma legítima (mesma força epistêmica) não pode reprovar o texto | READY | plano congelado junto do F1; desenvolvimento nas discussões de 2024, conferência nas de 2023; regra de aceite: falso `fail` cai na conferência, recall da 0.13 (cautela retirada) igual, R9 sem perder linha |
| F3 | P1 | A7, parte 3: edições que o planner propõe em 37 das 120 discussões, lidas com rubrica fixada antes | READY | leitura descritiva por modelo, não humana; sem afirmação de qualidade; muda produto só se achar dano confirmado |
| F4 | P0 | R9 nos corpora novos (falso alarme do `compare` em texto nunca visto) | READY | `FRESH_HOLDOUT`; código congelado na abertura da medida |
| F5 | P1 | atlas: cobertura além de um referente e do Centro-Sul | READY | só fonte primária verificada, com licença, números como impressos; sem fonte assim, `NOT_FOUND` registrado |
| H1 | — | revisão humana cega (critérios 1–3 da 1.0) | BLOCKED (pessoas) | pacote pronto em `../v012-integral-evidence/v014-c2/` |
| H2 | — | holdout independente | BLOCKED (pessoas) | precisa de textos escolhidos fora da equipe; o F4 não o substitui |
| H3 | — | B4 condensação; B9 Codex e Gemini | BLOCKED (medição; hosts) | herdado da v0.14 |
| H4 | — | issues externas: Engine #11/#12, Assertiva #18 | BLOCKED (mantenedores) | conferir estado no fechamento |
| E1 | P0 | qualificação final, CI manual, merge; candidata se houver mudança de produto | READY | depois de F1–F5 |

## Log

- 21/12/2026: F0. Rodada aberta a partir de `main` `d6dddd4`. Limpeza de `%TEMP%` autorizada pelo mantenedor: 4,8 GB liberados; ferramentas do rascunho copiadas para `../v012-integral-evidence/tools/`.

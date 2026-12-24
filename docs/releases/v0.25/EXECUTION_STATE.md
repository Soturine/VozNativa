# v0.25: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v025-foreign-quotes`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.24](../v0.24/EXECUTION_STATE.md#encerramento-24122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, no máximo duas tentativas por hipótese. Aberta a pedido do mantenedor em 24/12/2026 ("pode abrir a v0.25 começando pela citação em francês") |
| Base | `main` `1998e79` (tag `v0.24.0rc1` em `ed893d6`; depois dela, só o registro do encerramento) |
| Branch | `evolution/v025-foreign-quotes` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; apagar a branch e as worktrees desta rodada |
| Autorizado depois | tag `v0.25.0rc1` e pre-release (24/12/2026, depois do merge) |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Critério de entrada

O da v0.22: três ou mais falsos alarmes, correção automática que estraga texto certo ou furo de fidelidade.

| Padrão | Decisão |
|---|---|
| "J'ai tendance à regarder": a correção automática estraga uma citação em francês | entra (T3): correção automática que estraga texto certo |
| a correção automática altera texto entre aspas em qualquer idioma, contra a promessa da SKILL ("citações" não mudam) e contra o próprio `compare` | entra (T3): achado ao reproduzir o caso acima |
| "os izibongo" (2), "DOs observada" (1), "Estas abrangem" (1) | não entram; só sugestão, menos de três cada |

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | décimo segundo conjunto, por regra antes de qualquer texto, com um estrato de trechos estrangeiros marcados por quem editou a página | DONE | `scripts/v025_build_conference_corpora.py`; manifestos em `evals/v025/` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3 | P0 | citação e trecho estrangeiro: sem correção automática | DONE | `2b221e4` e `aadc38f`, duas tentativas |
| T4 | P0 | conferência: código congelado contra o novo, uma vez | DONE | nenhum critério falhou; o 4 passa pela letra, com ganho mínimo ([AUDIT](AUDIT.md#o-critério-4-sem-enfeite)) |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| E1 | P0 | qualificação final, CI manual e merge | DONE | CI #150 (8/8); PR #29, `781d849` |

## Encerramento (24/12/2026)

Trabalho encerrado e integrado. Resultado: candidata `0.25.0rc1`, não a 1.0 estável.

| Item | Estado |
|---|---|
| Merge | PR #29 → `main` `781d849`; a diferença para a cabeça conferida pela CI manual #150 (8/8, `9ef7a45`) está só em caminhos de evidência |
| Tag e release | tag anotada `v0.25.0rc1` em `781d849`, autorizada pelo mantenedor; [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.25.0rc1); Latest continua `v0.10.0`; sem PyPI |
| Branches e PRs | branch da rodada apagada (remota e local); as duas worktrees da rodada removidas; nenhum PR aberto |
| Conjuntos | `news-thirteenth`, `science-2025c` e `foreign-wiki` passam a ser desenvolvimento; uma próxima conferência precisa de conjunto novo. Restam 122 artigos de 2025 guardados e nunca lidos |
| Próxima rodada | não aberta |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas e separam a candidata da 1.0. O pacote está pronto em [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md); falta escolher quem responde e enviar.
2. **`compare` e citação longa:** ele não reconhece citação com mais de 300 caracteres, então mudar uma palavra nela não gera o alerta de citação. É furo de fidelidade e cumpre o critério de entrada. Pede plano próprio, porque muda alertas graves.
3. **Trecho estrangeiro no meio de uma frase em português**, sem aspas: um erro posto nele ainda é corrigido (40 de 56). Nenhum dano em texto publicado.
4. **Correção recusada pela trava derruba as outras** do mesmo texto: visto só com erro injetado em data.
5. **Outros padrões registrados**, só como sugestão: lista no [AUDIT.md](AUDIT.md#registrado-sem-correção) e no da [v0.24](../v0.24/AUDIT.md#padrões-registrados-sem-correção).
6. **Herdados sem mudança:** acionamento da Skill em pedido só de época ou região; fontes de conversa, comunidades digitais e regionalidade de 1929 a 1993; B9 (Codex e Gemini); composto sem hífen com substantivo; P3 do planner com uma pista fraca sozinha.

## Log

- 24/12/2026: T0. Rodada aberta a partir de `main` `1998e79`, a pedido do mantenedor.
- 24/12/2026: T2. Plano, regra dos conjuntos e instrumento congelados em `90778cf`.
- 24/12/2026: T3, primeira tentativa (`2b221e4`). Em 8 conjuntos já lidos, 3 citações com mais de 300 caracteres ainda perderam uma palavra: a definição de citação do `compare` para nesse tamanho.
- 24/12/2026: T3, segunda tentativa (`aadc38f`). A citação vai até a marca que a fecha, dentro do parágrafo; é mais larga que a do `compare`, ao contrário do que o plano dizia. "do" sai da lista de palavras só inglesas.
- 24/12/2026: o instrumento foi corrigido antes de qualquer texto novo. Ele contava como citação alterada a mesma palavra repetida fora dela, e lia como citação a prosa entre duas. Agora usa uma definição própria, igual para os dois códigos.
- 24/12/2026: T1. `science-2025c` (120) e `foreign-wiki` (74: 60 em francês e 14 em inglês, dos 60 previstos, no limite de 3.000 páginas) prontos; notícias em coleta.
- 24/12/2026: T4. Conferência única nos três conjuntos novos (`90778cf` contra `aadc38f`): nenhum critério falhou, e nenhuma correção veio depois.
- 24/12/2026: CI manual #150 em `9ef7a45`, 8/8; registrada em `evals/qualification/external.json`. PR #29.
- 24/12/2026: merge `781d849` (PR #29); tag `v0.25.0rc1` e pre-release publicadas; branch e worktrees removidas; seção "Encerramento" registrada.

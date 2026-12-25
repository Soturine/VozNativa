# v0.29: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v029-proofread-quotes`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.28](../v0.28/EXECUTION_STATE.md#encerramento-24122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, no máximo duas tentativas. Aberta em 24/12/2026 sob a autorização do mantenedor para as versões seguintes ("vai fazendo todas as versoes proximas de forma autonoma, sem me perguntar, dando merge e tals") |
| Base | `main` `62702fd`; em `voznativa/`, o código da `0.27.0rc1` |
| Branch | `evolution/v029-proofread-quotes` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; tag `v0.29.0rc1` e pre-release; publicar a página; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Critério de entrada

O da v0.22: três ou mais falsos alarmes, correção automática que estraga texto certo ou furo de fidelidade.

| Padrão | Decisão |
|---|---|
| PROOFREAD corrige dentro da citação que atravessa parágrafos (75 de 79 e 58 de 82) | entra (T3): correção automática que altera uma fala citada |
| `compare` na mesma citação | não entra: reprovado duas vezes na v0.28 |
| dois tracinhos (`″`) no lugar da aspa | não entra: visto em uma fonte só |

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | décimo sexto conjunto, por regra antes de qualquer texto | DONE | `scripts/v029_build_conference_corpora.py`; manifestos em `evals/v029/` e `evals/v028/SOURCE_RANDOM_MANIFEST.json` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3 | P0 | sem correção automática no que pode ser citação entre parágrafos | DONE | `52e7d41`, uma tentativa |
| T4 | P0 | leitura das passagens e conferência: código congelado contra o novo, uma vez | DONE | todos os critérios cumpridos ([AUDIT](AUDIT.md)) |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| E1 | P0 | qualificação final, CI manual, merge, tag, pre-release e página | DONE | ver "Encerramento" |

## Encerramento (25/12/2026)

Versão publicada como candidata. A Latest continua `v0.10.0`.

| Item | Estado |
|---|---|
| Merge | PR #34 → `main` `058f12f`; a diferença para a cabeça conferida pela CI manual #155 (8/8, `43bdb1c`) está só em caminhos de evidência |
| Tag e pre-release | `v0.29.0rc1` em `058f12f`; não há `0.28` |
| Página | publicada em `058f12f` e conferida no ar |
| Branches e PRs | branch da rodada apagada (remota e local); as duas worktrees removidas; nenhum PR aberto |
| Conjuntos | `cross-voices-2`, `cross-source-2` e `source-random` passam a ser desenvolvimento |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas e separam a candidata da 1.0. O pacote está pronto em [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md).
2. **Trecho estrangeiro no meio de uma frase em português**, sem aspas: um erro posto nele ainda é corrigido (40 de 56, na v0.25). Primeiro item da próxima rodada, porque é a última correção automática conhecida que altera texto alheio.
3. **`compare` na citação que atravessa parágrafos:** sem proteção; reprovado duas vezes na v0.28.
4. **Dois falsos alarmes com correção automática**, um caso cada: "serem os homens homens" e "daqui há de levar".
5. **Dois tracinhos (`″`) no lugar da aspa** e a aspa de abrir no fim da frase, comuns na Global Voices.
6. **Um sinal solto entre espaços**, a **correção recusada que derruba as outras** e os padrões herdados: itens 3, 5 e 6 da [v0.27](../v0.27/EXECUTION_STATE.md#encerramento-24122026), sem mudança.

## Log

- 24/12/2026: T0. Rodada aberta a partir de `main` `62702fd`.
- 24/12/2026: T3. Feito em `52e7d41`, na primeira tentativa. Nos conjuntos já lidos, o PROOFREAD altera 1 de 318 citações entre parágrafos (eram 276) e não perde nenhuma das 3.730 correções nos conjuntos sorteados; nos dirigidos perde 31 de cerca de 1.777, quase todas depois de uma aspa esquecida.
- 24/12/2026: T4, leitura da Global Voices: 109 passagens, 29 que não são citação, registradas antes de medir.
- 25/12/2026: T4, leitura do sorteio do Wikisource: 5 passagens, todas citações. A medida espera a leitura do terceiro conjunto.
- 25/12/2026: T1 e T4, leitura do segundo conjunto dirigido do Wikisource: 101 passagens, 5 que não são citação. Os três conjuntos estão lidos e registrados; nenhum foi medido até este commit.
- 25/12/2026: T4. Conferência única nos três conjuntos: 178 de 178 citações saem iguais (eram 40), 18 de 2.364 correções em prosa perdidas, nenhum resultado do `compare` muda. A T3 entra na versão.
- 25/12/2026: qualificação local em `43bdb1c`: tudo passa, menos `review:pty`, que não roda aqui. CI manual #155 no mesmo commit, 8/8; registrada em `evals/qualification/external.json`. PR #34.
- 25/12/2026: merge `058f12f` (PR #34); tag `v0.29.0rc1` e pre-release publicadas; página atualizada; branch e worktrees removidas; seção "Encerramento" registrada.

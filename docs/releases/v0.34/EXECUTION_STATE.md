# v0.34: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v034-ter-existential`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.33](../v0.33/EXECUTION_STATE.md#encerramento-25122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | encerramento finito, no máximo duas tentativas. Aberta em 25/12/2026 sob a autorização do mantenedor para as versões seguintes ("vai fazendo todas as versoes proximas de forma autonoma, sem me perguntar, dando merge e tals") |
| Base | `main` `bc4eb6f`; em `voznativa/`, o código da `0.33.0rc1` |
| Branch | `evolution/v034-ter-existential` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; tag `v0.34.0rc1` e pre-release; publicar a página; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Critério de entrada

O da v0.22: três ou mais falsos alarmes, correção automática que estraga texto certo ou furo de fidelidade.

| Padrão | Decisão |
|---|---|
| aviso de "ter" no lugar de "haver" quando alguém ou alguma coisa tem algo ("Tem uma licenciatura em Direito.") | entra (T3): 77 de 77 avisos falsos em 1,16 milhão de palavras |
| aviso de "para mim" antes de infinitivo quando a construção é a da norma ("é difícil para mim aceitar") | entra (T3): cerca de 9 em cada 10 dos 43 avisos lidos |
| correções automáticas, fora a palavra repetida | nada a fazer: 15 casos distintos em 4,45 milhões de palavras; 14 certos e um numa frase em espanhol |
| palavra repetida que é do texto | não entra: aguarda a decisão do mantenedor ([v0.31](../v0.31/AUDIT.md#decisão-que-cabe-ao-mantenedor)) |

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | varredura em texto publicado e instrumento | DONE | `scripts/experiments/v034_ter.py` |
| T2 | P0 | plano congelado antes da correção | DONE | [PLAN.md](PLAN.md) |
| T3 | P0 | "ter" e "para mim": o aviso só aparece quando o que vem escrito mostra o uso informal | REPROVADA | uma tentativa, `a1cbb06`; retirada ([AUDIT](AUDIT.md)) |
| T4 | P0 | leitura dos avisos e conferência: código congelado contra o novo, uma vez | DONE | 492 avisos lidos em `ed05816`; critérios 3 e 5 reprovados |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | pacote pronto: [HUMAN_REVIEW.md](../v0.24/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| E1 | P0 | qualificação final, CI manual, merge; sem tag, porque o código é o da `0.33.0rc1` | DONE | ver "Encerramento" |

## Encerramento (25/12/2026)

Trabalho encerrado e integrado, **sem versão nova**: as duas regras foram reprovadas e o produto é o da `0.33.0rc1`.

| Item | Estado |
|---|---|
| Merge | PR #39 → `main` `b803591`; a diferença para a cabeça conferida pela CI manual #160 (8/8, `4e7ffb4`) está só em caminhos de evidência |
| Tag e release | nenhuma; a pre-release mais nova continua `v0.33.0rc1` e a Latest, `v0.10.0` |
| Página | sem mudança |
| Branches e PRs | branch da rodada apagada (remota e local); as duas worktrees removidas; nenhum PR da rodada aberto |
| Conjuntos | os 492 avisos lidos passam a ser desenvolvimento |

A v0.35 não foi aberta: espera as duas decisões abaixo.

Pendências herdadas:

1. **Aviso de "ter" por "haver"** e **palavra repetida que é do texto:** aguardam a decisão do mantenedor ([auditoria desta rodada](AUDIT.md#decisão-que-cabe-ao-mantenedor), [auditoria da v0.31](../v0.31/AUDIT.md#decisão-que-cabe-ao-mantenedor)).
2. **Aviso de "para mim" antes de infinitivo:** falta tratar a opinião em começo de oração e as palavras em -er e -or que não são verbos.
3. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas e separam a candidata da 1.0.
4. **As demais** do "Encerramento" da [v0.33](../v0.33/EXECUTION_STATE.md#encerramento-25122026), sem mudança.

## Log

- 25/12/2026: T0. Rodada aberta a partir de `main` `bc4eb6f`. A varredura não achou outra correção automática que estrague texto; o alvo é um aviso que erra quase sempre.
- 25/12/2026: T3, primeira tentativa, congelada antes de abrir as fontes da conferência; 16 casos de teste falham no código congelado. Suíte: 2.052 passam, 3 pulados.
- 25/12/2026: T4, leitura: 492 avisos do código congelado. "Ter": 1 certo em 150 nos artigos e 78 em 150 nas discussões. "Para mim": 30 certos em 192. Rótulos registrados antes de rodar o código novo.
- 25/12/2026: T4, conferência, **reprovada**: "ter" mantém 16 de 79 avisos certos (mínimo 50%); "para mim" cala 89 de 162 falsos (mínimo 85%). Uma segunda versão não passa nem nos casos em que foi ajustada; por isso não houve segunda conferência. Critério 7 NOT_RUN.
- 25/12/2026: CI manual #160 em `4e7ffb4`, 8/8. Suíte local: 2.048 passam, 3 pulados.
- 25/12/2026: merge `b803591` (PR #39); branch e worktrees removidas; seção "Encerramento" registrada.

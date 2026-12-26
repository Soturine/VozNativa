# v0.43: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.43`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do registro da [v0.42](../v0.42/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 26/12/2026: abrir a versão seguinte sem perguntar |
| Alvo | `SKILL.md`: "O essencial" e a tabela de resultado do `compare` |
| Base | `main` `78f81d0`, produto `0.42.0rc1` |
| Branch | `evolution/v0.43` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| C1 | P0 | comando da Skill que o host aceita de primeira | DONE (passou na segunda tentativa) | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-passou-nos-seis-critérios) |
| N2 | P1 | texto pedido como curto sai curto | DONE | [AUDIT.md](AUDIT.md#resultado) |
| N1 | P1 | "corrija os erros": a Skill deixa passar erro | REFUTADO: os que ficam estão em falas citadas, e ela avisa | [AUDIT.md](AUDIT.md#corrija-os-erros-não-era-defeito) |
| N3 | P1 | `compare` acusa falha crítica quando a mudança só corrige um engano ("julho de de 2020") | READY (próxima rodada) | [AUDIT.md](AUDIT.md#achado-para-a-próxima) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #169 8/8; PR #47; merge `fb4c881`; tag e pre-release `v0.43.0rc1` |

## Log

- 26/12/2026: rodada aberta a partir de `main` `78f81d0`. Diagnóstico: em 143 de 275 sessões reais o host barrou um comando da Skill.
- 26/12/2026: primeira tentativa, `bf2fec1`: reprovou no critério 6.
- 26/12/2026: segunda tentativa, `bf73c81`, com 64 textos novos: passou nos seis critérios.
- 26/12/2026: CI manual [#169](https://github.com/Soturine/VozNativa/actions/runs/51932570614) sobre `df8fa86`: 8 de 8. Suíte local: 2.141 testes, 3 pulados.
- 26/12/2026: PR #47 integrado em `fb4c881`; tag e pre-release `v0.43.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.44 abre em seguida, pelo item N3.

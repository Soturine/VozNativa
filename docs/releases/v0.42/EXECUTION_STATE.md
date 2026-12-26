# v0.42: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.42`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do registro da [v0.41](../v0.41/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | do mantenedor, em 26/12/2026: abrir a v0.42 testando a Skill com textos reais |
| Alvo | `SKILL.md`: descrição e "O essencial" |
| Base | `main` `7112a84`, produto `0.41.0rc1` |
| Branch | `evolution/v0.42` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar a branch e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| S1 | P0 | a Skill é usada e confere quando o pedido faz outro texto | DONE (passou na segunda tentativa) | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-passou-nos-seis-critérios) |
| S2 | P2 | sorteio só de fontes que a política deixa enviar | DONE | `evals/test_v042_skill_made_texts.py` |
| N1 | P1 | "corrija os erros": a Skill deixa passar erro que o motor ou a leitura pegaria | READY (próxima rodada) | [AUDIT.md](AUDIT.md#o-preço) |
| N2 | P2 | e-mail "curto" sai longo | READY (próxima rodada) | [AUDIT.md](AUDIT.md#o-preço) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #168 8/8; PR #46; merge `f7ad7e7`; tag e pre-release `v0.42.0rc1` |

## Log

- 26/12/2026: rodada aberta a partir de `main` `7112a84`. Diagnóstico em textos reais: em e-mails e resumos, a Skill foi usada em 7 de 16 e o `compare` em nenhum.
- 26/12/2026: primeira tentativa, `889769d`: reprovou nos critérios 1, 2, 3 e 5.
- 26/12/2026: segunda tentativa, `82e86ca`, com 90 textos novos: passou nos seis critérios.
- 26/12/2026: CI manual [#168](https://github.com/Soturine/VozNativa/actions/runs/51921132937) sobre `495ef71`: 8 de 8. Suíte local: 2.135 testes, 3 pulados.
- 26/12/2026: PR #46 integrado em `f7ad7e7`; tag e pre-release `v0.42.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.43 abre em seguida, pelo item N1.

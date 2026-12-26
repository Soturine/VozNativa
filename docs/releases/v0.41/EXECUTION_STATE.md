# v0.41: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.41`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do registro da [v0.40](../v0.40/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | do mantenedor, em 26/12/2026: abrir a v0.41 começando por fazer a Skill usar a busca de enganos |
| Alvo | `SKILL.md` e a resposta do `atlas orthography` em texto antigo |
| Base | `main` `a98d52d`, produto `0.40.0rc1` |
| Branch | `evolution/v0.41` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar a branch e as worktrees desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| S1 | P0 | a Skill consulta antes de corrigir texto antigo | DONE (passou na segunda tentativa) | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-passou-nos-seis-critérios) |
| S2 | P1 | `atlas orthography`: dizer quando não procurou; lista de palavras desconhecidas | DONE | `evals/test_v041_skill_old_text.py` |
| S3 | P2 | coletor de sessões: hash da Skill sem `__pycache__` | DONE | [AUDIT.md](AUDIT.md#coletor-de-sessões) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #167 8/8; PR #45; merge `27f2d3a`; tag e pre-release `v0.41.0rc1` |

## Log

- 26/12/2026: rodada aberta a partir de `main` `a98d52d`. Linha de base em seis trechos reais: o comando rodou em nenhum, e uma sessão modernizou o texto inteiro.
- 26/12/2026: primeira tentativa, `c64e6fd`: reprovou no critério 5 (4 trechos mexidos contra 2).
- 26/12/2026: segunda tentativa, `3e6ef00`, com vinte trechos novos: passou nos seis critérios.
- 26/12/2026: CI manual [#167](https://github.com/Soturine/VozNativa/actions/runs/51906300099) sobre `5919907`: 8 de 8. Suíte local: 2.131 testes, 3 pulados.
- 26/12/2026: PR #45 integrado em `27f2d3a`; tag e pre-release `v0.41.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.42 não foi aberta.

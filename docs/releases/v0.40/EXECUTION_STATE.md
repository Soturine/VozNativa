# v0.40: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.40`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do registro da [v0.39](../v0.39/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | do mantenedor, em 26/12/2026: adotar a regra de plural da v0.38 (D1) e abrir a v0.40; depois, adotar também a busca de enganos em texto antigo (D3) |
| Alvo | a regra de plural; texto em grafia antiga, onde a sessão real da v0.39 mostrou que nem o modelo nem o leitor distinguiam grafia de época e engano |
| Base | `main` `d61d201`, produto `0.39.0rc1` |
| Branch | `evolution/v0.40` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar a branch e as worktrees desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios. **A D2 não foi adotada** |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| P1 | P1 | regra de plural de `cf7188b` | DONE (decisão do mantenedor) | [AUDIT da v0.38](../v0.38/AUDIT.md#decisão-que-cabe-ao-mantenedor); `evals/test_v038_plural_agreement.py` |
| O1 | P0 | `compare`: a mesma palavra em grafia antiga e nova | DONE (passou na primeira) | [PLAN.md](PLAN.md#resultado-da-o1-passou-na-primeira-tentativa) |
| O2 | P1 | grafia atestada na época ou engano de digitação | FAILED (duas tentativas); adotada pela D3 | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-reprovou-no-critério-8-e-a-o2-saiu) |
| O3 | P1 | Skill: grafia de época; sessões reais | DONE (empate) | [AUDIT.md](AUDIT.md) |
| D3 | — | adotar a O2 de `f55b182` | DONE (decisão do mantenedor) | [PLAN.md](PLAN.md#decisão-que-cabe-ao-mantenedor-d3) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da [v0.39](../v0.39/AUDIT.md#decisões-que-cabem-ao-mantenedor) mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #166 8/8; PR #44; merge `3fd16ac`; tag e pre-release `v0.40.0rc1` |

## Log

- 26/12/2026: rodada aberta a partir de `main` `d61d201`. Regra de plural reaplicada sem conflito.
- 26/12/2026: a leitura da carta de 1911 na v0.39 estava errada: "seos" e "abrio" são grafias atestadas (14 e 51 livros). Registro corrigido.
- 26/12/2026: O1. Plano em `e156f0e`, código em `020c839`, rótulos em `0dc20b2`. Passou nos cinco critérios. O R9 foi refeito: a primeira execução foi descartada porque a pasta mudou enquanto ela rodava.
- 26/12/2026: O2 reprovou nas duas tentativas (`020c839`, `f55b182`) e saiu em `6d2509c`; as listas ficaram com o que a O1 usa, e o resultado da O1 não mudou.
- 26/12/2026: O3. 12 sessões, empate: 39 de 39 em cada braço.
- 26/12/2026: a CI #165, sobre `4335288`, foi cancelada: o código ia mudar com a D3.
- 26/12/2026: D3 adotada em `4cdea14`, com o código medido em `f55b182`. Duas sessões reais: textos certos, mas a Skill não rodou o comando em nenhuma.
- 26/12/2026: CI manual [#166](https://github.com/Soturine/VozNativa/actions/runs/51899718610) sobre `d41160b`: 8 de 8. Suíte local: 2.126 testes, 3 pulados.
- 26/12/2026: PR #44 integrado em `3fd16ac`; tag e pre-release `v0.40.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.41 não foi aberta.

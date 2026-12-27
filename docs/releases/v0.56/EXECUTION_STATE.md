# v0.56: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.56`;
> 3. confirmar que o `git status` está limpo;
> 4. ler "Onde parou" e a "Fila", e retomar o primeiro item em andamento ou `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.55](../v0.55/EXECUTION_STATE.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 27/12/2026: abrir as versões seguintes sem perguntar |
| Alvo | a resposta que nega a comparação feita (N9), o original que cita outra língua (N22) e duas fontes numa linha de PDF (PDF2) |
| Base | a v0.55, ainda em conferência quando esta rodada abriu |
| Branch | `evolution/v0.56` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios, publicar qualquer dado dos documentos privados |

## Onde parou (27/12/2026)

As três partes passaram, a resposta e a outra língua na segunda conferência ([resultado](PLAN.md#segunda-conferência-passou)). **Próximo passo:** a qualificação final (E1). As rodadas seguintes já estão abertas: `evolution/v0.57` (concordância e "devido as"), `evolution/v0.58` (fim de frase e troca de lado), `evolution/v0.59` (perguntar só sobre o que ficou) e `evolution/v0.60` (nome no lugar de outro).

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N9 | P1 | resposta que compara e diz que não comparou | DONE | [PLAN.md](PLAN.md#segunda-conferência-passou) |
| N22 | P1 | original com trechos em outra língua | DONE | [PLAN.md](PLAN.md#segunda-conferência-passou) |
| PDF2 | P1 | duas fontes do mesmo tamanho numa linha de PDF, e "fi" com os bytes trocados | DONE | [PLAN.md](PLAN.md#segunda-conferência-passou) |
| H1b | P1 | pacote da revisão cega com 30 pares ou mais (o atual tem 18) | READY, depois do N9 | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| N23 | P2 | "devido o atraso", "a séculos" (há) e concordância que o `diagnose` não vê ("os mesmo sistema", "uma vez definida as rotas") | READY | sentenças inventadas |
| N16 | P1 | causa inventada pelo resumo só vira pergunta | tentado e recusado como falha; continua pergunta | [v0.54](../v0.54/PLAN.md#o-que-foi-medido-e-recusado) |
| N15 | P2 | com corte pedido, alegação que vira fato | READY, raro: 1 caso claro em 1.719 textos | herdado |
| N18 | P2 | placar trocado ("3x1" → "3x2") não é falha com corte pedido | READY, raro: 11 trechos em 1.590 textos | herdado |
| N20 | P2 | com corte pedido, troca entre nomes da própria notícia pode passar como pergunta | READY | 2 de 107 na [v0.53](../v0.53/AUDIT.md#limites) |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (se for defeito em uso real) | [v0.45](../v0.45/PLAN.md) |
| N12 | P2 | explicação em tópicos sempre reprova | a lista numerada foi corrigida; o resto continua READY (24 de 3.080 textos) | [AUDIT.md](AUDIT.md) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| H3 | P2 | conversa, DF e vocabulário de 1932 a 1993 | BLOCKED (fonte) | [SOURCES](../v0.54/SOURCES.md) |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #179 8/8; PR #57; merge `10d9e4c`; tag e pre-release `v0.56.0rc1` |

## Log

- 27/12/2026: rodada aberta durante a conferência da v0.55. Os alvos vieram da fila dela e da leitura das falhas da v0.54.
- 27/12/2026: o ensaio com 60 pedidos já usados achou mais dois defeitos, corrigidos antes do plano: a página que dizia "não está no original" do que está numa citação, e "art. 53" fora do "artigo 53".
- 27/12/2026: primeira conferência, 360 sessões: três critérios reprovaram. As causas foram lidas e corrigidas, e a segunda tentativa foi congelada antes do sorteio.
- 27/12/2026: segunda conferência, 560 sessões em textos novos: passou nos dez critérios.
- 27/12/2026: `compare --plain` parava com erro quando a negação era dita de outro jeito; corrigido, com teste.
- 27/12/2026: CI manual [#179](https://github.com/Soturine/VozNativa/actions/runs/52109215830) sobre `8f5ab6f`: 8 de 8. Suíte local: 2.292 passaram, 4 puladas, nenhuma falha.
- 27/12/2026: PR #57 integrado em `10d9e4c`; tag e pre-release `v0.56.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.57 continua em `evolution/v0.57`.

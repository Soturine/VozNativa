# v0.66: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.66`;
> 3. confirmar que o `git status` está limpo;
> 4. ler "Onde parou" e a "Fila", e retomar o primeiro item em andamento ou `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.65](../v0.65/EXECUTION_STATE.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 27/12/2026: abrir as versões seguintes sem perguntar |
| Alvo | formas que os livros escolares dão como erradas (N33) e o particípio sem o plural (N32) |
| Base | `main` em `ed7efc2`, v0.65 fechada |
| Branch | `evolution/v0.66` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios, publicar qualquer dado dos documentos privados |

## Onde parou (27/12/2026)

A segunda tentativa passou em 17 dos vinte tipos, e a quarta medida fechou o critério 3 ([resultado](PLAN.md#resultado-da-segunda-tentativa-17-tipos-passaram-três-saíram)). **Próximo passo:** a qualificação final (E1).

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N18 | P1 | número do original no lugar de outro, placar inclusive, passa sem aviso | DONE | [v0.61](../v0.61/PLAN.md) |
| N33 | P1 | "se ele propor", "tinha chego", "tratam-se de", "cujo o", "ela têm", "das 8h as 18h", "mandato de prisão" e outras formas de livro escolar | DONE, como sugestão; "a aquela", "meia cansada" e "segue anexo as" ficaram fora | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-17-tipos-passaram-três-saíram) |
| N31 | P1 | "esta sendo", "mais ele não veio", "não e verdade", "tem haver com", "trás resultados", "os documentos está"; "tem" por "têm" com o sujeito longe | DONE, como sugestão | [v0.65](../v0.65/PLAN.md#resultado-da-segunda-tentativa-oito-tipos-passaram-um-saiu) |
| N32 | P2 | "foram realizado", "foi feita duas reuniões": o particípio sem o plural | DONE, como sugestão | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-17-tipos-passaram-três-saíram) |
| N30 | P1 | "ainda sim", "existe a séculos", "graças as", "os alunos tem", "pelo metais", "destaca-se as obras", "foi realizado a venda", "de das" | DONE, como sugestão | [PLAN.md](../v0.64/PLAN.md#resultado-da-segunda-tentativa-passou) |
| N28 | P1 | texto reprovado por um valor que o original tem, escrito de outro jeito | DONE | [v0.63](../v0.63/PLAN.md#resultado-da-segunda-tentativa-passou) |
| N29 | P2 | o mesmo com nome ou citação: "Moscou" para "Moscow", fala traduzida, "ONGs" para "organizações" | tentado e recusado: libera poucos textos, e metade dos órgãos trocados deixaria de reprovar | [PLAN.md](../v0.63/PLAN.md#o-que-foi-medido-e-recusado) |
| N20 | P1 | troca entre pessoas do próprio original passa sem pergunta | DONE para pessoas (61% apontadas) | [v0.62](../v0.62/PLAN.md) |
| N27 | P1 | num resumo pedido, a página pergunta pelo que saiu com a frase cortada | DONE | [v0.59](../v0.59/PLAN.md) |
| N24 | P1 | "E. coli", "D. João", "et al. (2016)": a frase seguia e o programa a cortava | DONE | [v0.58](../v0.58/PLAN.md) |
| N4 | P1 | `role_or_order_swapped` acusa troca de lado sem troca | DONE | [v0.58](../v0.58/PLAN.md) |
| N26 | P2 | "uma vez definida as rotas": o particípio que não concorda | falhou duas vezes; fora do programa | [v0.57](../v0.57/PLAN.md) |
| H1b | P1 | pacote da revisão cega com 30 pares ou mais | DONE: 36 pares | [HUMAN_REVIEW.md](../v0.62/HUMAN_REVIEW.md) |
| N16 | P1 | causa inventada pelo resumo só vira pergunta | tentado e recusado como falha; continua pergunta | [v0.54](../v0.54/PLAN.md#o-que-foi-medido-e-recusado) |
| N15 | P2 | com corte pedido, alegação que vira fato | READY, raro: 1 caso claro em 1.719 textos | herdado |
| N12 | P2 | explicação em tópicos sempre reprova | a lista numerada foi corrigida na v0.56; o resto continua READY (24 de 3.080 textos) | [v0.56](../v0.56/AUDIT.md) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.62/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| H3 | P2 | conversa, DF e vocabulário de 1932 a 1993 | BLOCKED (fonte) | [SOURCES](../v0.54/SOURCES.md) |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #188 8/8; PR #66; merge `eca3637`; tag e pre-release `v0.66.0rc1` |

## Log

- 27/12/2026: rodada aberta. De 152 frases inventadas com formas de livro escolar, a v0.65 apontava 15.
- 27/12/2026: primeira conferência, 482 achados lidos: `why_form` e `entre_mim` reprovam.
- 27/12/2026: segunda, 463 achados lidos: 17 tipos passam, três saem. A terceira medida, das formas, reprova duas de 3.186; corrigido, a quarta passa com zero de 2.951. O tempo do `diagnose` subiu 4,5%.
- 27/12/2026: CI manual [#188](https://github.com/Soturine/VozNativa/actions/runs/52196613054) sobre `bc28add`: 8 de 8. Suíte local: 2.363 passaram, 4 puladas, nenhuma falha.
- 27/12/2026: PR #66 integrado em `eca3637`; tag e pre-release `v0.66.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.67 fechou sem versão; a rodada seguinte é a [v0.68](../v0.68/EXECUTION_STATE.md).

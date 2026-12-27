# v0.65: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.65`;
> 3. confirmar que o `git status` está limpo;
> 4. ler "Onde parou" e a "Fila", e retomar o primeiro item em andamento ou `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.64](../v0.64/EXECUTION_STATE.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 27/12/2026: abrir as versões seguintes sem perguntar |
| Alvo | palavras trocadas por outras parecidas ("esta" por "está", "mais" por "mas", "haver" por "a ver") e plural perdido (N31) |
| Base | `main` em `044b864`, v0.64 fechada |
| Branch | `evolution/v0.65` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios, publicar qualquer dado dos documentos privados |

## Onde parou (27/12/2026)

A segunda tentativa passou em oito dos nove tipos, e a terceira medida fechou o critério 2 ([resultado](PLAN.md#resultado-da-segunda-tentativa-oito-tipos-passaram-um-saiu)). **Próximo passo:** a qualificação final (E1).

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N18 | P1 | número do original no lugar de outro, placar inclusive, passa sem aviso | DONE | [v0.61](../v0.61/PLAN.md) |
| N31 | P1 | "esta sendo", "mais ele não veio", "não e verdade", "tem haver com", "trás resultados", "os documentos está"; "tem" por "têm" com o sujeito longe | DONE, como sugestão | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-oito-tipos-passaram-um-saiu) |
| N32 | P2 | "foram realizado", "foi feita duas reuniões": o particípio sem o plural (tipo que saiu do N31) | READY; antes, separar os substantivos ("eram calçado") e o gerúndio cortado ("estão tentado") | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-oito-tipos-passaram-um-saiu) |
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
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #187 8/8; PR #65; merge `1569067`; tag e pre-release `v0.65.0rc1` |

## Log

- 27/12/2026: rodada aberta. Escrevi 86 frases inventadas com erros comuns de quem escreve; o programa apontava 9.
- 27/12/2026: primeira conferência, 470 achados: `esta_estar` errou 12% e `plural_accent`, 11%. Reprovou.
- 27/12/2026: segunda conferência, 459 achados: 97% certos nos oito tipos que ficaram; `participle_number` errou 12,5% e saiu. O critério 2 falhou em cinco formas; corrigido, com nova medida em textos que as regras não viram.
- 27/12/2026: terceira medida, só das formas: 2.983 aplicadas em textos novos, nenhuma reprovada fora de citação. O tempo subiu 1,5%.
- 27/12/2026: CI manual [#187](https://github.com/Soturine/VozNativa/actions/runs/52172254529) sobre `f4edd39`: 8 de 8. Suíte local: 2.354 passaram, 4 puladas, nenhuma falha.
- 27/12/2026: PR #65 integrado em `1569067`; tag e pre-release `v0.65.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.66 continua em `evolution/v0.66`.

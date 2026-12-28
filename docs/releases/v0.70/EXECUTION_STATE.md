# v0.70: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.70`;
> 3. confirmar que o `git status` está limpo;
> 4. ler "Onde parou" e a "Fila", e retomar o primeiro item em andamento ou `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.69](../v0.69/EXECUTION_STATE.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 27/12/2026: abrir as versões seguintes sem perguntar |
| Alvo | hífen e palavra composta; lugar do pronome; verbo que não combina com quem age; vírgula entre sujeito e verbo (N36, N37) |
| Base | branch da v0.69 em `8081bfe`, com a v0.66 pronta e a v0.68 na última medida |
| Branch | `evolution/v0.70` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios, publicar qualquer dado dos documentos privados |

## Onde parou (28/12/2026)

Oito tipos passaram e três saíram ([resultado](PLAN.md#resultado-da-segunda-tentativa-três-dos-cinco-ficam-de-fora)). **Próximo passo:** a qualificação final (E1).

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N36 | P1 | "segunda feira", "recém nascido", "auto-estima", "dia-a-dia" | DONE, como sugestão | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-três-dos-cinco-ficam-de-fora) |
| N37 | P1 | "não encontrei-o", "que tornou-se", "proporam", "eles quer", "a turma saíram", "vende-se ovos", "o dono da padaria, chegou" | DONE, como sugestão, menos "a turma saíram", "vende-se ovos" e "mais melhor", que falharam duas vezes e ficaram fora | [PLAN.md](PLAN.md#resultado-da-segunda-tentativa-três-dos-cinco-ficam-de-fora) |
| N35 | P1 | "bom censo", "a medida que", "devem haver", "falta dois dias", "dois pão" | DONE, como sugestão | [v0.68](../v0.68/PLAN.md) |
| N34 | P1 | "a policia chegou", "voce", "votacao"; "excessão", "atravez" | DONE, como sugestão, só em texto corrido | [v0.69](../v0.69/PLAN.md#resultado-os-dois-tipos-passaram) |
| N18 | P1 | número do original no lugar de outro, placar inclusive, passa sem aviso | DONE | [v0.61](../v0.61/PLAN.md) |
| N33 | P1 | "se ele propor", "tinha chego", "tratam-se de", "cujo o", "ela têm", "das 8h as 18h", "mandato de prisão" e outras formas de livro escolar | DONE, como sugestão | [v0.66](../v0.66/PLAN.md) |
| N31 | P1 | "esta sendo", "mais ele não veio", "não e verdade", "tem haver com", "trás resultados", "os documentos está"; "tem" por "têm" com o sujeito longe | DONE, como sugestão | [v0.65](../v0.65/PLAN.md#resultado-da-segunda-tentativa-oito-tipos-passaram-um-saiu) |
| N32 | P2 | "foram realizado", "foi feita duas reuniões": o particípio sem o plural | DONE, como sugestão | [v0.66](../v0.66/PLAN.md) |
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
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #191 8/8; PR #69; merge `f1d9c5b`; tag e pre-release `v0.70.0rc1` |

## Log

- 27/12/2026: rodada aberta, empilhada sobre a v0.69.
- 27/12/2026: primeira conferência, 309 achados lidos: seis tipos passaram, cinco reprovaram.
- 27/12/2026: segunda tentativa, 35 achados dos tipos raros: quatro ficam, três saem.
- 28/12/2026: formas: cinco medidas com casos raros; o `diagnose` passa a conferir cada forma antes de oferecer, e a última medida deu zero em 29.191.
- 28/12/2026: a trava levou o tempo a 19% a mais; barateada, com os mesmos avisos em 73.788 parágrafos, 3,3% a 3,7%.
- 28/12/2026: portão de privacidade: um achado, um caminho de pasta inventado num comentário desta rodada, já trocado; aceito com `--allow`. Não é dado de ninguém.
- 28/12/2026: CI manual [#191](https://github.com/Soturine/VozNativa/actions/runs/52240609253) sobre `7c05272`: 8 de 8. Suíte local: 2.391 passaram, 4 puladas, nenhuma falha.
- 28/12/2026: PR #69 integrado em `f1d9c5b`; tag e pre-release `v0.70.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.71 continua em `evolution/v0.71`.

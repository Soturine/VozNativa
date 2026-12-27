# v0.55: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.55`;
> 3. confirmar que o `git status` está limpo;
> 4. ler "Onde parou" e a "Fila", e retomar o primeiro item em andamento ou `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.54](../v0.54/AUDIT.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | ordem permanente do mantenedor, repetida em 27/12/2026: abrir as versões seguintes sem perguntar |
| Alvo | ler PDF de verdade (PDF1) e a crase e o acento do texto acadêmico (N21) |
| Base | `29235fa`, registro da v0.54; produto `0.54.0rc1` |
| Branch | `evolution/v0.55` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios, publicar qualquer dado dos documentos privados |

## Onde parou (27/12/2026)

O PDF passou. A correção automática de crase e acento reprovou duas vezes e virou sugestão. **Próximo passo:** a qualificação final (E1). As rodadas seguintes já estão abertas em `evolution/v0.56` (outra língua, resposta que nega a comparação) e `evolution/v0.57` (concordância e "devido as").

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| PDF1 | P0 | `pdf extract` separa cabeçalho, número de linha e tabela do texto, e une o parágrafo que a página cortou | DONE | [PLAN.md](PLAN.md#resultado-do-pdf-e32273c-passou) |
| N21 | P1 | crase e acento que sobram ou faltam no texto acadêmico | DONE, só como sugestão | [PLAN.md](PLAN.md#segunda-tentativa) |
| N9 | P1 | algumas respostas comparam e ainda escrevem "não comparei com o original" | READY, alvo da v0.56 | recontado com busca mais estreita: 124 de 2.061 sessões que compararam; em 108 a comparação foi o último passo, então a frase é falsa. A própria Skill ensina a frase |
| H1b | P1 | pacote da revisão cega com 30 pares ou mais (o atual tem 18) | READY, depois do N9 | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| N22 | P1 | original com trechos em outra língua: o resumo traduz, e a data, o número ou o "não" traduzido parece inventado | READY | causas lidas nos 23 ensaios que reprovam na [v0.54](../v0.54/PLAN.md#resultado-c65a6ba-passou): a maioria cita blogs em inglês, espanhol ou eslovaco. Não é do gênero ensaio |
| N23 | P2 | "devido o atraso", "a séculos" (há) e concordância que o `diagnose` não vê ("os mesmo sistema", "uma vez definida as rotas") | READY | sentenças inventadas, a partir das classes vistas no piloto |
| N16 | P1 | causa inventada pelo resumo só vira pergunta | tentado e recusado como falha; continua pergunta | [v0.54](../v0.54/PLAN.md#o-que-foi-medido-e-recusado) |
| N15 | P2 | com corte pedido, alegação que vira fato | READY, raro: 1 caso claro em 1.719 textos | herdado |
| N18 | P2 | placar trocado ("3x1" → "3x2") não é falha com corte pedido | READY, raro: 11 trechos em 1.590 textos | herdado |
| N20 | P2 | com corte pedido, troca entre nomes da própria notícia pode passar como pergunta | READY | 2 de 107 na [v0.53](../v0.53/AUDIT.md#limites) |
| N4 | P2 | `role_or_order_swapped` acusa troca de lado sem troca | READY (se for defeito em uso real) | [v0.45](../v0.45/PLAN.md) |
| N12 | P2 | explicação em tópicos sempre reprova | READY (24 de 3.080 textos; só 1 reprova por isso) | herdado |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](../v0.39/HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado |
| H3 | P2 | conversa, DF e vocabulário de 1932 a 1993 | BLOCKED (fonte) | [SOURCES](../v0.54/SOURCES.md) |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #178 8/8; PR #56; merge `6fe427b`; tag e pre-release `v0.55.0rc1` |

## Log

- 27/12/2026: rodada aberta sobre o registro da v0.54, `29235fa`. Os alvos saíram da medição privada, e nada dos documentos entra aqui.
- 27/12/2026: três leitores de PDF comparados; `pypdfium2` escolhido pela qualidade e pela licença.
- 27/12/2026: a checagem "a correção passa no próprio `compare`" achou um defeito de fora do alvo: "à uma oficina" era lida como uma hora. Corrigido antes do plano.
- 27/12/2026: conferência do PDF, 60 artigos novos: passou. A primeira leitura não valeu, porque comparou uma versão com ela mesma, e foi refeita.
- 27/12/2026: um artigo colhido para a v0.56 parava a leitura com erro; corrigido aqui, com o mesmo resultado nos 60.
- 27/12/2026: crase e acento reprovaram no critério 7 (11 de 150 erradas), e de novo na segunda tentativa (5 de 150). A correção automática nova saiu; ficou a sugestão.
- 27/12/2026: CI manual [#178](https://github.com/Soturine/VozNativa/actions/runs/52096558459) sobre `b1f2c8b`: 8 de 8. Suíte local: 2.272 testes, 4 pulados.
- 27/12/2026: PR #56 integrado em `6fe427b`; tag e pre-release `v0.55.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.56 continua em `evolution/v0.56`: original com trechos em outra língua.

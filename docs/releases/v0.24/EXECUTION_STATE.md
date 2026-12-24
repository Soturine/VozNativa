# v0.24: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v024-crase`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.23](../v0.23/EXECUTION_STATE.md#encerramento-23122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | o mesmo da v0.23: encerramento finito, no máximo duas tentativas por hipótese. Aberta a pedido explícito do mantenedor em 23/12/2026 ("pode abrir a v0.24 começando pela crase") |
| Base | `main` `fff0189` (tag `v0.23.0rc1` em `6c9074d`; depois dela, só o registro do encerramento) |
| Branch | `evolution/v024-crase` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; apagar a branch e as worktrees desta rodada |
| Autorizado depois | tag `v0.24.0rc1` e pre-release, se a CI passar e o PR entrar na `main` (24/12/2026); segunda conferência, além das duas tentativas do mandato (24/12/2026) |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Critério de entrada

Vale a regra de parada da v0.22: só vira correção o padrão com três ou mais falsos alarmes, a correção automática que estraga texto certo ou o furo de fidelidade.

| Padrão | Casos | Decisão |
|---|---|---|
| "à escolar": a correção automática tira uma crase certa | 1 na conferência da v0.23; reproduzido com "à líder", "à titular", "à militar", "à repórter" e outras (12 de 12 frases sintéticas certas) | entra (T3) |
| "à tomar vacina", "à ser usada": crase errada que passa sem aviso desde a v0.22 | parte dos 347 de 3.522 erros injetados nos textos já lidos | entra (T3): a causa é a mesma |
| "as fdp"; "Ações como estas mantém"; "fizeram um minuto de silêncio"; "por muitos está" | 1 cada, só sugestão | não entram; continuam registrados |

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| T0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento |
| T1 | P0 | décimo primeiro conjunto, por regra antes de qualquer texto: notícias e ciência como antes, mais dois estratos com "à" antes de palavra em -ar/-er/-ir (notícias e discursos), escolhidos pela forma e não por lista | DONE | regra em `35c34f4`; janela de ciência trocada de 2014 para 2025 antes de baixar 2025; `crase-speech` trouxe 1 texto dos 60 (a forma é rara na fala de plenário) |
| T2 | P0 | plano congelado antes da primeira medida | DONE | [PLAN.md](PLAN.md), `88edaa6` |
| T3 | P0 | crase antes de palavra em -ar/-er/-ir: separar o verbo do adjetivo e do nome | DONE (código) | `9f4c4f7`, segunda tentativa; causa: `_CRASE` toma toda palavra com essas terminações por infinitivo, e a exceção da v0.22 toma por adjetivo toda palavra seguida de feminino |
| T4 | P0 | primeira conferência: código congelado contra o novo | DONE | `88edaa6` contra `9f4c4f7`: 5 de 6 critérios passam; o 6 falha pela letra (1 caso em `crase-speech`, um nome); dano novo em "à super terça-feira" |
| T5 | P0 | "super" e nomes estrangeiros em -er: corrigir | DONE (código) | `a26ea4a`; plano em [PLAN_2.md](PLAN_2.md) |
| T6 | P0 | segunda conferência, em conjunto novo | DONE | três conjuntos, uma vez cada (`5820a76`, `be0ea1b`): os seis critérios passaram; ver [AUDIT](AUDIT.md#crase-t3-a-t6) |
| F1 | P0 | trecho apagado nas pontas do texto | DONE | `efa5889`; medido em texto não lido |
| F2 | P0 | literal hexadecimal ("0x1F") sem proteção | DONE | `c9f46bb` |
| F3 | P0 | redação de segredos e de texto do usuário: sonda sintética e correção | DONE | `c9f46bb` |
| F4 | P1 | atlas: "histórico" depende do relógio | DONE | `f72bfa6` |
| F5 | P1 | atlas: vocabulários datados de 1853, 1898 e 1928 | DONE | `f72bfa6`; Amadeu Amaral (1920) sem cópia acessível |
| F6 | P0 | B4 condensação: rubrica registrada antes e medida, ou bloqueio mantido com o motivo | DONE (`NOT_ADOPTED`) | `cbd5603`; motivo em [PLAN_3.md](PLAN_3.md#b4-condensação) |
| F7 | P1 | tarefas ao vivo no Claude Code: positiva, sem acionamento e com abstenção | DONE | 16 sessões; descrição ampliada testada e desfeita pela regra (`9f20d07`, `90579e0`) |
| F8 | P0 | matriz de promessas única e cumulativa; pacote H1/H2 atualizado | DONE | `6fe755a`; [PROMISE_MATRIX.md](PROMISE_MATRIX.md); [HUMAN_REVIEW.md](HUMAN_REVIEW.md) |
| F9 | P0 | "começa a partir de" e "começou à falar" no `compare`, achado na F7 | DONE | `665226c` |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o T1 não o substitui |
| H3 | — | herdados sem mudança: B4 condensação; B9 Codex e Gemini; composto sem hífen com substantivo; P3 do planner com uma pista fraca sozinha; fontes licenciadas de conversa, comunidades digitais e regionalidade entre 1889 e 1994 | BLOCKED (medição; hosts; léxico; fonte) | herdado |
| E1 | P0 | qualificação final, CI manual e merge | DONE | CI #149 (8/8); PR #28, `ed893d6` |

## Encerramento (24/12/2026)

Trabalho encerrado e integrado. Resultado: candidata `0.24.0rc1`, não a 1.0 estável.

| Item | Estado |
|---|---|
| Merge | PR #28 → `main` `ed893d6`; a diferença para a cabeça conferida pela CI manual #149 (8/8, `e023f53`) está só em caminhos de evidência |
| Tag e release | tag anotada `v0.24.0rc1` em `ed893d6`, autorizada pelo mantenedor; [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.24.0rc1); Latest continua `v0.10.0`; sem PyPI |
| Branches e PRs | branch da rodada apagada (remota e local); as quatro worktrees da rodada removidas; nenhum PR aberto |
| Conjuntos | os da primeira conferência (`news-eleventh`, `science-2025`, `crase-news`, `crase-speech`) e os da segunda (`news-twelfth`, `science-2025b`, `crase-science`) passam a ser desenvolvimento; uma próxima conferência precisa de conjunto novo |
| Próxima rodada | não aberta |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas e separam a candidata da 1.0. O pacote está pronto em [HUMAN_REVIEW.md](HUMAN_REVIEW.md); falta escolher quem responde e enviar.
2. **Achado mais sério da conferência**, sem correção: numa citação em francês ("tendance à regarder"), a correção automática tira o acento. Cumpre o critério de entrada.
3. **Skill:** em pedido só de época ou região, pode não ser acionada (2 de 4). A descrição mais larga acionou num pedido alheio e foi desfeita.
4. **Outros padrões registrados**, só como sugestão: lista no fim do [AUDIT.md](AUDIT.md#padrões-registrados-sem-correção).
5. **Falta fonte:** conversa espontânea, comunidades digitais, regionalidade de 1929 a 1993 e o interior de São Paulo (Amadeu Amaral, 1920, sem cópia acessível).
6. **Herdados sem mudança:** B9 (Codex e Gemini); composto sem hífen com substantivo; P3 do planner com uma pista fraca sozinha. B4 (condensação) deixa de ser pendência: `NOT_ADOPTED`.

## Log

- 23/12/2026: T0. Rodada aberta a partir de `main` `fff0189`, a pedido do mantenedor.
- 23/12/2026: T2 e T3. Plano congelado em `88edaa6`; correção em `9f4c4f7`, com teste vermelho antes.
- 23/12/2026: T1. A janela de ciência de 2014 não serve: 139 artigos decididos, nenhum aproveitado, porque as páginas usam uma marcação antiga, sem a seção de discussão que a regra lê. Nenhum texto foi lido nem guardado. A janela passa a ser 2025, nunca usada, e o conjunto se chama `science-2025` onde o plano diz `science-2014`. O script de medida muda só nesse nome; o código congelado do produto continua `88edaa6`.
- 23/12/2026: T4. Primeira conferência em 252 textos: crases certas tiradas pela correção automática, 6 no congelado e 1 no novo; falsos alarmes, 11 e 6; erros reais apontados, 7 e 8. O critério 6 falha pela letra, e "à super terça-feira" é dano novo.
- 24/12/2026: o mantenedor decidiu corrigir "super" e conferir de novo em texto novo, e autorizou a tag e a pre-release se a CI passar. Plano e regra da segunda conferência registrados antes da correção.
- 24/12/2026: T5 e T6. Correção em `a26ea4a`; `news-twelfth` conferido uma vez, sem nenhum critério falhando nele.
- 24/12/2026: o mantenedor ampliou o mandato da rodada (fidelidade, privacidade, atlas, condensação, matriz e pacote humano), tudo dentro da v0.24. Fila F1 a F8 e critérios em [PLAN_3.md](PLAN_3.md), antes das correções.
- 24/12/2026: F1 a F9 concluídos, cada um com teste vermelho antes; resultados em [AUDIT.md](AUDIT.md).
- 24/12/2026: a coleta de ciência parou com o disco cheio, depois de 1.938 artigos. As decisões gravadas estavam inteiras, e ela seguiu delas com a mesma regra até o limite de 2.400.
- 24/12/2026: T6. `science-2025b` e `crase-science` conferidos uma vez. Os seis critérios passaram.
- 24/12/2026: Observatory com o vocabulário datado à parte e os gates lidos da matriz nova; verificação no navegador, 89 de 89.
- 24/12/2026: CI manual #149 em `e023f53`, 8/8; registrada em `evals/qualification/external.json`. PR #28.
- 24/12/2026: merge `ed893d6` (PR #28); tag `v0.24.0rc1` e pre-release publicadas; branch e worktrees removidas; seção "Encerramento" registrada.

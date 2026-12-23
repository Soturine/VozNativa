# v0.20: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v020-participles`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.19](../v0.19/EXECUTION_STATE.md#encerramento-22122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | o mesmo da v0.19 (rodadas autônomas; autorizações e proibições da v0.14), ampliado em 22/12/2026 pelo mandato de consolidação linguística: a v0.20 agrupa as entregas coerentes desta rodada (atlas e épocas, gêneros e corpus, motor, qualificação) em vez de abrir uma versão por ocorrência gramatical; encerramento finito, com a melhor candidata honesta |
| Base | `main` `faadb8c` (tag `v0.19.0rc1` em `903e125`; depois dela, só o registro do encerramento) |
| Branch | `evolution/v020-participles` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; candidata (tag anotada + pre-release) se houver mudança de produto qualificada; apagar as branches integradas desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.15](../v0.15/EXECUTION_STATE.md#estados), incluindo `FRESH_HOLDOUT`.

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| M0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento; `docs/releases/v0.20/EXECUTION_STATE.md` em `EVIDENCE_PATHS`, com teste |
| M1 | P0 | sétimo conjunto de conferência, escolhido por regra antes de qualquer correção: notícias depois das 720 páginas já usadas e ciência de 2018 | DONE | regra `476c853`; 120 notícias e 120 artigos SciELO 2018; manifestos `bc402c2` |
| M2 | P0 | plano congelado antes da primeira medida no conjunto novo | DONE | [PLAN](PLAN.md), `49d6cd8` (= código congelado) |
| M3 | P0 | diagnóstico de concordância: pronome antes de particípio, no tempo composto ("tendo alguns assinalado") | TESTED_LOCAL | `79a66f8`; desenvolvimento em catorze corpora: só o falso alarme visado some, nenhum erro injetado perdido, R9 idêntico; o sétimo conjunto não tem o padrão (M4): conferido só no desenvolvimento |
| M4 | P0 | conferência única no conjunto novo: código congelado contra o novo | DONE | uma vez, congelado `49d6cd8` contra o novo `bcd5a11` (worktree): os seis critérios passam; erros injetados, sinais, gênero, planner e R9 idênticos; 9 sinais lidos: 7 reais, 2 falsos alarmes ("e e-mails", "as qualifica"). Depois dela, `e265ad3` corrige "e e-mails" (não conferido; o sétimo conjunto vira desenvolvimento). Evidência: `v020-m4` |
| A1 | P0 | atlas: `in_text` sem período (texto de 1850 recebia opção de inquérito de 2014) e sem aviso de sentido | TESTED_LOCAL | `4e5e879`; `regional check --period`; `sense_checked`, `other_senses`, `evidence_period`; `51ee2b8` (achado do Q1): `--period atual` = últimos 25 anos, com aviso de evidência não reverificada; capital chega aos packs pelo estado; `summary` separa packs e atlas |
| A2 | P0 | atlas: dados novos verificáveis, além de dois estudos de capitais | PARTIAL | `4e5e879`: ALiB QSL 85 (libélula), interior, 225 localidades, presença por estado (CC BY 4.0, lido do PDF); atestações 121 → 178; sem evidência 2 → 1 (DF); só capital 15 → 4. Mais referentes: poucos estudos com números e licença aberta; o site do ALiB falhou no TLS (não contornado) |
| A3 | P1 | atlas: dimensão histórica (evidência datada fora de 1994-2021) | NOT_RUN | sem evidência regional datada antes de 1994 com fonte verificável e licença; o volume 2 do ALiB é só impresso. A abstenção por período (A1) cobre o risco |
| G1 | P1 | gêneros: pedido explícito contra inferência, gêneros híbridos e conflitos (romance histórico em diálogo, notícia de saúde, ensaio acadêmico em primeira pessoa, manual com citação em inglês) | TESTED_LOCAL | `407744a`: o gênero explícito do catálogo leva sua família (`router_genre`) ao diagnóstico, ao planner e ao motor; o registro padrão continua o do valor dado. Medida em 787 textos com gênero explícito: 164 mudam (152 literários); edições planejadas literárias 85 → 0, acadêmicas 133 → 75, jornalísticas iguais; nenhum plano passa de sem mudança a edição. Custo: 8 correções automáticas em ficção do século XIX viram licença literária |
| C1 | P1 | corpus: um estrato além de notícias e SciELO (prosa literária, cartas e discursos de domínio público, de várias épocas), escolhido por regra antes da leitura | MEASURED_SMALL | regra `0e68fdb`; 28 discursos (1823-1979; nenhuma carta passou na regra; o conjunto de candidatos se esgotou). Congelado = novo; 5 sinais: 2 reais, 3 falsos alarmes; planner 2 edições, 1 errada. `8990785` trata os quatro casos errados; desenvolvimento: erros injetados idênticos, mais "todos as confessavam" e uma edição de "partilha" somem, R9 idêntico exceto essa edição. Evidência: `v020-c1`, `v020-dev-new3`, `v020-dev-r9b` |
| Q1 | P1 | teste ao vivo: a skill consulta o atlas de fato num pedido regional e histórico e preserva o contexto | MEASURED_SMALL | Claude Code 2.1.317, haiku, três pedidos, 2 sessões com skill + 1 sem. Sem skill: "guri" e "gurizada" sem fonte, inclusive em 1850. Com skill em `0e68fdb`: 1850 abstém (2/2), conto regionalista só corrige "parde" (2/2), Porto Alegre hoje perde a opção do atlas (2/2: `--period atual` recusado, `abstain` dos packs lido como resposta). Depois de `51ee2b8`: Porto Alegre hoje dá "guri" com fonte, escala estadual e idade da amostra (2/2); 1850 ainda abstém (2/2). Evidência: `v020-q1`, `v020-q1b` |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o M1 não o substitui |
| H3 | — | herdados sem mudança: B4 condensação; B9 Codex e Gemini; clítico + verbo fora da coordenação ("e as reúne"); composto sem hífen ("os conta próprias"); P3 com uma pista fraca sozinha (`sci-0048`) | BLOCKED (medição; hosts; léxico) | herdado; o C1 trata só o prefixo à parte, não o composto com substantivo; novo limite: clítico antes de verbo em -a ("as qualifica", M4) |
| E1 | P0 | qualificação final, CI manual e merge; candidata se houver mudança de produto | DONE | PR #19; CI manual #144 (51214805525) em `030c776`, 8/8; merge `79264da`; tag `v0.20.0rc1` e pre-release |

## Encerramento (22/12/2026)

Rodada encerrada dentro do mandato de consolidação. Resultado: candidata `0.20.0rc1`, não a 1.0 estável.

| Item | Estado final |
|---|---|
| Merge | PR #19 → `main` `79264da`; a diferença para a cabeça conferida pela CI manual #144 (8/8, `030c776`) está só em caminhos de evidência (`ci_evidence`: PASS, `evidence_only`) |
| Tag e release | tag anotada `v0.20.0rc1` em `79264da`; [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.20.0rc1); Latest continua `v0.10.0`; sem PyPI |
| Branches e PRs | branch da rodada apagada (remota e local); nenhuma PR aberta; worktrees `../v020-frozen` e `../v020-m4` removidas |
| Ponto qualificado | a tag `v0.20.0rc1`; depois dela, a `main` recebe só este registro |
| Conjuntos | o sétimo conjunto (`news-seventh`, `science-2018`) e o estrato histórico passam a ser desenvolvimento; uma próxima conferência precisa de um oitavo conjunto |
| Próxima rodada | não aberta: o mandato manda parar e não abrir rodada gramatical por caso isolado |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2). Dependem de pessoas de fora da equipe e são o que separa a candidata da 1.0.
2. **Conferido só no desenvolvimento:** M3 (pronome antes de particípio), as quatro regras do C1 e "e e-mails" (feita depois da conferência).
3. **Atlas:** evidência regional datada antes de 1994 (A3, NOT_RUN); DF sem evidência; AC, RO, RR e SE só com capital; mais referentes dependem de estudos com números e licença aberta.
4. **Limites registrados:** clítico antes de verbo em -a ("as qualifica"); estrato histórico pequeno e sem cartas.
5. **Herdados sem mudança:**
   - composto sem hífen com substantivo ("os conta próprias");
   - P3 com uma pista fraca sozinha (`sci-0048`);
   - "e as reúne";
   - B4 (condensação);
   - B9 (Codex e Gemini).

## Log

- 22/12/2026: M0. Rodada aberta a partir de `main` `faadb8c`.
- 22/12/2026: M1–M3. Sétimo conjunto por regra (`476c853`); plano congelado (`49d6cd8`); M3 em `79a66f8`.
- 22/12/2026: mandato de consolidação recebido; fila ampliada (A, G, C, Q). A1 e A2 parcial em `4e5e879`.
- 22/12/2026: G1 (`407744a`); regra do estrato histórico (`0e68fdb`); Q1 ao vivo e achado corrigido (`51ee2b8`); manifestos (`bc402c2`); C1 (`8990785`); M4 uma vez; correção pós-conferência (`e265ad3`). Medida final: dezesseis corpora e o estrato histórico, erros injetados idênticos, R9 idêntico (`v020-dev-new4`, `v020-dev-r9c`). Suíte 1864 passed, 3 skipped.
- 22/12/2026: E1. Release `030c776`; PR #19 aberta; CI manual #144 em `030c776`, 8/8; registrada em `evals/qualification/external.json`.
- 22/12/2026: merge `79264da` (PR #19); tag `v0.20.0rc1` e pre-release; branch e worktrees removidas; seção "Encerramento" registrada.

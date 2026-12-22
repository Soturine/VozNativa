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
| M1 | P0 | sétimo conjunto de conferência, escolhido por regra antes de qualquer correção: notícias depois das 720 páginas já usadas e ciência de 2018 | PARTIAL | regra `476c853`; notícias baixadas (120); SciELO 2018 em andamento |
| M2 | P0 | plano congelado antes da primeira medida no conjunto novo | DONE | [PLAN](PLAN.md), `49d6cd8` (= código congelado) |
| M3 | P0 | diagnóstico de concordância: pronome antes de particípio, no tempo composto ("tendo alguns assinalado") | TESTED_LOCAL | `79a66f8`; desenvolvimento em catorze corpora: só o falso alarme visado some, nenhum erro injetado perdido, R9 idêntico; falta a conferência (M4) |
| M4 | P0 | conferência única no conjunto novo: código congelado contra o novo | BLOCKED (download) | o download do SciELO 2018 está lento; roda quando terminar. As mudanças do atlas (A*) não entram nas medidas da conferência (diagnóstico, gênero, planner) |
| A1 | P0 | atlas: `in_text` sem período (texto de 1850 recebia opção de inquérito de 2014) e sem aviso de sentido | TESTED_LOCAL | `4e5e879`; `regional check --period`; `sense_checked`, `other_senses`, `evidence_period`; `51ee2b8` (achado do Q1): `--period atual` = últimos 25 anos, com aviso de evidência não reverificada; capital chega aos packs pelo estado; `summary` separa packs e atlas |
| A2 | P0 | atlas: dados novos verificáveis, além de dois estudos de capitais | PARTIAL | `4e5e879`: ALiB QSL 85 (libélula), interior, 225 localidades, presença por estado (CC BY 4.0, lido do PDF); TO ganha evidência, estados só com capital 15 → 4; mais referentes: READY |
| A3 | P1 | atlas: dimensão histórica (evidência datada fora de 1994-2021) | READY | — |
| G1 | P1 | gêneros: pedido explícito contra inferência, gêneros híbridos e conflitos (romance histórico em diálogo, notícia de saúde, ensaio acadêmico em primeira pessoa, manual com citação em inglês) | TESTED_LOCAL | `407744a`: o gênero explícito do catálogo leva sua família (`router_genre`) ao diagnóstico, ao planner e ao motor; o registro padrão continua o do valor dado. Medida em 787 textos com gênero explícito: 164 mudam (152 literários); edições planejadas literárias 85 → 0, acadêmicas 133 → 75, jornalísticas iguais; nenhum plano passa de sem mudança a edição. Custo: 8 correções automáticas em ficção do século XIX viram licença literária |
| C1 | P1 | corpus: um estrato além de notícias e SciELO (prosa literária, cartas e discursos de domínio público, de várias épocas), escolhido por regra antes da leitura | PARTIAL | regra `0e68fdb` (cartas e discursos datados de autores brasileiros, 1800-1980, Wikisource); download em andamento |
| Q1 | P1 | teste ao vivo: a skill consulta o atlas de fato num pedido regional e histórico e preserva o contexto | MEASURED_SMALL | Claude Code 2.1.317, haiku, três pedidos, 2 sessões com skill + 1 sem. Sem skill: "guri" e "gurizada" sem fonte, inclusive em 1850. Com skill em `0e68fdb`: 1850 abstém (2/2), conto regionalista só corrige "parde" (2/2), Porto Alegre hoje perde a opção do atlas (2/2: `--period atual` recusado, `abstain` dos packs lido como resposta). Depois de `51ee2b8`: Porto Alegre hoje dá "guri" com fonte, escala estadual e idade da amostra (2/2); 1850 ainda abstém (2/2). Evidência: `v020-q1`, `v020-q1b` |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o M1 não o substitui |
| H3 | — | herdados sem mudança: B4 condensação; B9 Codex e Gemini; clítico + verbo fora da coordenação ("e as reúne"); composto sem hífen ("os conta próprias"); P3 com uma pista fraca sozinha (`sci-0048`) | BLOCKED (medição; hosts; léxico) | herdado |
| E1 | P0 | qualificação final, CI manual e merge; candidata se houver mudança de produto | READY | — |

## Log

- 22/12/2026: M0. Rodada aberta a partir de `main` `faadb8c`.
- 22/12/2026: M1–M3. Sétimo conjunto por regra (`476c853`); plano congelado (`49d6cd8`); M3 em `79a66f8`.
- 22/12/2026: mandato de consolidação recebido; fila ampliada (A, G, C, Q). A1 e A2 parcial em `4e5e879`.

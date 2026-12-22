# v0.19: fila de execução

> **Documento de retomada (HANDOFF).** É o único estado durável desta rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v019-clitics-adverbs-repeats`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.18](../v0.18/EXECUTION_STATE.md#encerramento-22122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | o mesmo da v0.18: rodadas autônomas, sem parar para perguntar; valem as autorizações e proibições da v0.14. O pedido desta rodada é tratar os padrões novos que a conferência da v0.18 registrou |
| Base | `main` `afc5dd5` (tag `v0.18.0rc1` em `473b7c1`; depois dela, só o registro do encerramento) |
| Branch | `evolution/v019-clitics-adverbs-repeats` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; candidata (tag anotada + pre-release) se houver mudança de produto qualificada; apagar as branches integradas desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os mesmos da [v0.15](../v0.15/EXECUTION_STATE.md#estados), incluindo `FRESH_HOLDOUT`.

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| L0 | P0 | abertura: fila, caminho de evidência da CI, branch | DONE | este documento; `docs/releases/v0.19/EXECUTION_STATE.md` em `EVIDENCE_PATHS`, com teste |
| L1 | P0 | sexto conjunto de conferência: notícias depois das 600 páginas já usadas e ciência de 2019, escolhido por regra antes de qualquer correção | DONE | regra `2309eba`, manifestos `d93c0d8`; 120 + 120 itens, sem sobreposição com conjuntos anteriores |
| L2 | P0 | plano congelado antes da primeira medida no conjunto novo | DONE | [PLAN](PLAN.md), `78cb2eb` (= código congelado) |
| L3 | P0 | diagnóstico de concordância. Casos: clítico antes de verbo em -em ("as doses, as utilizem"); modificador de composto inglês sem k, w ou y ("as big techs"); advérbio de tempo depois de determinante ("Esses agora"); "todos" como objeto depois de "a" ("a todos trouxe"); final inclusivo com barra e a preposição "sob" ("estagiárias/os sob") | FRESH_HOLDOUT | `361d32b`; todos os casos somem no desenvolvimento, sem erro injetado perdido; na conferência saem "das big techs" e "Muitos agora"; o clítico, "a todos" e a barra só puderam ser conferidos no desenvolvimento (o sexto conjunto não tem o padrão) |
| L4 | P1 | repetição: uma série de três ou mais palavras iguais ("teste teste teste") é deliberada, não deslize | QUALIFIED | `361d32b`; critério do plano atingido no desenvolvimento ("teste teste" quatro vezes); o sexto conjunto não tem série; nenhuma repetição real perdida |
| L5 | P0 | conferência única no conjunto novo: código congelado contra o novo | DONE | os seis critérios passam; falsos alarmes 3 → 1, nenhum deslize real perdido; R9 572/572 e 648/648; [AUDIT](AUDIT.md#l5--conferência-única-código-congelado-78cb2eb-contra-o-novo-d93c0d8) |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o L1 não o substitui |
| H3 | — | herdados sem mudança: B4 condensação; B9 Codex e Gemini; clítico + verbo fora da coordenação ("e as reúne"); composto sem hífen ("os conta próprias"); P3 com pista fraca sozinha (`sci-0048`) | BLOCKED (medição; hosts; léxico) | herdado |
| E1 | P0 | qualificação final, CI manual e merge; candidata se houver mudança de produto | DONE | PR #18; CI manual #143 (51175982067) em `759eb62`, 8/8; merge `903e125`; tag `v0.19.0rc1` e pré-lançamento |

## Encerramento (22/12/2026)

Rodada encerrada dentro do mandato autônomo. Resultado: candidata `0.19.0rc1`, não a 1.0 estável.

| Item | Estado final |
|---|---|
| Merge | PR #18 → `main` `903e125`; a diferença para a cabeça conferida pela CI manual #143 (8/8, `759eb62`) está só em caminhos de evidência (`ci_evidence`: PASS, `evidence_only`) |
| Tag e release | tag anotada `v0.19.0rc1` em `903e125`; [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.19.0rc1); Latest continua `v0.10.0`; sem PyPI |
| Branches e PRs | branch da rodada apagada (remota e local); só `main` no GitHub; nenhuma PR aberta; worktree congelada `../v019-frozen` removida |
| Ponto qualificado | a tag `v0.19.0rc1`; depois dela, a `main` recebe só este registro |
| Conjuntos | o sexto conjunto (`news-sixth`, `science-2019`) foi lido na conferência e passa a ser desenvolvimento; uma próxima conferência precisa de um sétimo conjunto (Wikinotícias depois de 720 páginas; SciELO de 2018) |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2). Dependem de pessoas de fora da equipe; nenhuma rodada autônoma as resolve, e são o que separa a candidata da 1.0.
2. **Padrão novo da conferência**, registrado sem correção: pronome antes de particípio ("tendo alguns assinalado").
3. **Conferido só no desenvolvimento**, porque o sexto conjunto não tem o padrão:
   - o clítico antes de -em;
   - "a todos" como objeto;
   - a barra inclusiva;
   - a série de repetições.

   O composto inglês e o advérbio de tempo foram conferidos nos dois conjuntos.
4. **Herdados sem mudança:**
   - composto sem hífen ("os conta próprias");
   - P3 com uma pista fraca sozinha (`sci-0048`);
   - clítico + verbo fora da coordenação ("e as reúne");
   - B4 (condensação);
   - B9 (Codex e Gemini).

## Log

- 22/12/2026: L0. Rodada aberta a partir de `main` `afc5dd5`.
- 22/12/2026: L1–L5. Sexto conjunto por regra; plano congelado; L3 e L4 no desenvolvimento (suíte 1826, R9 idêntico nos doze corpora); conferência única com os seis critérios aprovados. Evidência em `../v012-integral-evidence/v019-*`.
- 22/12/2026: E1. PR #18 aberta; CI manual #143 em `759eb62`, 8/8; registrada em `evals/qualification/external.json`.
- 22/12/2026: merge `903e125` (PR #18); tag `v0.19.0rc1` e pre-release; branch e worktree congelada removidas; seção "Encerramento" registrada.

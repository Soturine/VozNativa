# v0.21: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v021-clitic-verbs`;
> 3. confirmar que o `git status` está limpo;
> 4. ler a "Fila" e retomar o primeiro item `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte do "Encerramento" da [v0.20](../v0.20/EXECUTION_STATE.md#encerramento-22122026). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | o mandato de consolidação da v0.20 (encerramento finito, uma versão por rodada, no máximo duas tentativas por hipótese), com rodadas autônomas. A rodada foi aberta a pedido explícito do mantenedor em 23/12/2026 ("pode abrir a v0.21 com os padrões novos"), não automaticamente |
| Base | `main` `7ac7cd6` (tag `v0.20.0rc1` em `79264da`; depois dela, só o registro do encerramento) |
| Branch | `evolution/v021-clitic-verbs` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; candidata (tag anotada + pre-release) se houver mudança de produto qualificada; apagar as branches integradas desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios |

## Estados

Os da [v0.15](../v0.15/EXECUTION_STATE.md#estados), incluindo `FRESH_HOLDOUT`, e os do mandato de consolidação (PASS, PARTIAL, MEASURED_SMALL, TESTED_LOCAL, BLOCKED, NOT_RUN, NOT_ADOPTED, ACCEPTED_RISK, N/A).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N0 | P0 | abertura: fila, caminho de evidência da CI e branch | DONE | este documento; `docs/releases/v0.21/EXECUTION_STATE.md` em `EVIDENCE_PATHS`, com teste |
| N1 | P0 | oitavo conjunto de conferência, escolhido por regra antes de qualquer correção: notícias depois das 840 páginas já usadas e ciência de 2017 | DONE | regra `e724427`; 120 notícias e 120 artigos SciELO 2017, sem sobreposição; manifestos `337d057` |
| N2 | P0 | plano congelado antes da primeira medida no conjunto novo | DONE | [PLAN](PLAN.md), `67f47f7` (= código congelado) |
| N3 | P0 | diagnóstico de concordância: clítico antes de verbo em -a com sufixo verbal ("as qualifica", conferência da v0.20) | TESTED_LOCAL | `344fcbb`; desenvolvimento em dezesseis corpora e no estrato histórico: só o falso alarme visado some, nenhum erro injetado perdido, R9 idêntico; o oitavo conjunto não tem o padrão: conferido só no desenvolvimento |
| N4 | P0 | conferência única no conjunto novo: código congelado contra o novo | DONE | uma vez, congelado `67f47f7` contra o novo `344fcbb` (worktree): os seis critérios passam; erros injetados, sinais, gênero, planner e R9 idênticos; 8 sinais lidos: 5 reais, 3 falsos alarmes ("à regular", com correção automática; "e os coloca"; "e as transforma"), registrados sem correção. Evidência: `v021-m4` |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | herdado |
| H2 | — | holdout independente | BLOCKED (pessoas) | herdado; o N1 não o substitui |
| H3 | — | herdados sem mudança: B4 condensação; B9 Codex e Gemini; "e as reúne" (agora com "e os coloca" e "e as transforma" do N4); crase antes de adjetivo em -ar ("à regular", N4); composto sem hífen com substantivo ("os conta próprias"); P3 com uma pista fraca sozinha (`sci-0048`); atlas histórico (A3 da v0.20) | BLOCKED (medição; hosts; léxico; fonte) | herdado |
| E1 | P0 | qualificação final, CI manual e merge; candidata se houver mudança de produto | DONE | PR #22; CI manual #146 (51252096821) em `ed6c56c`, 8/8 (a #145 ficou superada pelo merge da `main`); merge `92d2b0f`; tag `v0.21.0rc1` e pre-release |

## Encerramento (23/12/2026)

Rodada encerrada a pedido do mantenedor ("pode encerrar a rodada depois da CI"). Resultado: candidata `0.21.0rc1`, não a 1.0 estável.

| Item | Estado final |
|---|---|
| Merge | PR #22 → `main` `92d2b0f`; a diferença para a cabeça conferida pela CI manual #146 (8/8, `ed6c56c`) está só em caminhos de evidência (`ci_evidence`: PASS, `evidence_only`) |
| Tag e release | tag anotada `v0.21.0rc1` em `92d2b0f`; [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.21.0rc1); Latest continua `v0.10.0`; sem PyPI |
| Conteúdo de outra sessão | a tag inclui os PRs #20, #21 e #23, integrados na `main` durante a rodada; o PR #24 (rascunho, de outra sessão) fica fora |
| Branches e PRs | branch da rodada apagada (remota e local); worktrees `../v021-frozen` e `../v021-m4` removidas; aberta só a #24, de outra sessão |
| Ponto qualificado | a tag `v0.21.0rc1`; depois dela, a `main` recebe este registro |
| Conjuntos | o oitavo conjunto (`news-eighth`, `science-2017`) passa a ser desenvolvimento; uma próxima conferência precisa de um nono conjunto |
| Próxima rodada | não aberta |

Pendências herdadas:

1. **Revisão humana cega** e **holdout independente** (H1, H2): dependem de pessoas e separam a candidata da 1.0.
2. **Padrões novos da conferência**, registrados sem correção:
   - crase antes de adjetivo em -ar lida como infinitivo, com correção automática que tira uma crase certa ("à regular participação"). É o mais sério;
   - clítico depois de "e", antes de verbo em -a ("e os coloca", "e as transforma").
3. **Conferido só no desenvolvimento:** N3, porque o oitavo conjunto não tem o caso.
4. **Herdados sem mudança:**
   - composto sem hífen com substantivo;
   - P3 com uma pista fraca sozinha;
   - B4;
   - B9;
   - atlas histórico.

## Log

- 23/12/2026: N0. Rodada aberta a partir de `main` `7ac7cd6`, a pedido do mantenedor.
- 23/12/2026: N1–N4. Oitavo conjunto por regra; plano congelado; N3 no desenvolvimento (suíte 1868, R9 idêntico nos dezessete corpora); conferência única com os seis critérios aprovados. Evidência em `../v012-integral-evidence/v021-*`.
- 23/12/2026: E1. Release `78bd613`; PR #22 aberta; CI manual #145 em `78bd613`, 8/8; registrada em `evals/qualification/external.json`.
- 23/12/2026: a `main` recebeu, por outra sessão e a pedido do mantenedor, os PRs #20 (política de manutenção upstream) e #21/#23 (`redact.strip_paths`). A `main` (`b1ea6ba`) foi trazida para a branch por merge, sem force push; o único conflito foi no `CHANGELOG.md`, e os itens de "Unreleased" foram para a seção da 0.21.0rc1. Suíte 1872 passed; `validate_package.py` válido. As medidas congeladas (diagnóstico, planner, roteador, R9) não importam `redact`. Como o produto mudou depois da CI #145, a candidata precisa de uma segunda CI manual na cabeça nova.
- 23/12/2026: CI manual #146 em `ed6c56c`, 8/8; registrada em `evals/qualification/external.json`.
- 23/12/2026: merge `92d2b0f` (PR #22); tag `v0.21.0rc1` e pre-release; branch e worktrees removidas; seção "Encerramento" registrada.

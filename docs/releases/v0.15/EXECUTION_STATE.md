# Estado de execução e retomada — v0.15 (aberta em 21/12/2026)

> **Documento de retomada (HANDOFF).** Único estado durável desta rodada. Quem continuar: `git fetch origin`, `git switch evolution/v015-diagnosis-conference`, `git status` limpo, ler a "Fila" e retomar o primeiro item `READY`. Não repetir item `DONE`. A rodada parte do "Encerramento" da [v0.14](../v0.14/EXECUTION_STATE.md#encerramento-21122026). Evidência bruta fica fora do Git, conforme a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Mandato | o mantenedor abriu a rodada em 21/12/2026 e pediu as próximas rodadas de forma autônoma, sem parar para perguntar; valem as autorizações e proibições do mandato da v0.14 |
| Base | `main` `d6dddd4` (tag `v0.14.0rc1` em `24af006`; depois só documentação) |
| Branch | `evolution/v015-diagnosis-conference` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`; candidata (tag anotada + pre-release) se houver mudança de produto qualificada; apagar branches integradas desta rodada |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, conta alternativa, outros repositórios além de issues/PRs rastreadas |
| Disco | 9,1 GB livres depois da limpeza de `%TEMP%` autorizada pelo mantenedor (itens com mais de 24 h; sessão e registros preservados) |

## Estados

Os da [v0.14](../v0.14/EXECUTION_STATE.md#estados). `FRESH_HOLDOUT`: medido num conjunto novo, escolhido por regra mecânica e congelado antes de qualquer leitura, mas escolhido pela própria equipe; não é o holdout independente que a 1.0 pede.

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| F0 | P0 | abertura: fila, caminho de evidência da CI, branch | DONE | este documento; `docs/releases/v0.15/EXECUTION_STATE.md` em `EVIDENCE_PATHS` com teste |
| F1 | P0 | A7, parte 1: conjunto de conferência novo do diagnóstico, congelado antes de testar | DONE (medido); limites registrados | corpora `b329dc8`, plano `8c673a3`; crase, "seje", repetição e "haver" confirmados em texto novo; plural nas notícias novas 29/40, abaixo do intervalo; 19 sinais em texto publicado lidos (5 reais, 14 falsos); padrões novos registrados sem correção — [AUDIT](AUDIT.md#f1--diagnóstico-em-erros-injetados-e-em-texto-publicado-código-congelado) |
| F2 | P0 | A7, parte 2: cautela reescrita de forma legítima (mesma força epistêmica) não pode reprovar o texto | TESTED_LOCAL | falso `fail` 29/29 → 0 no desenvolvimento e 15/18 → 0/18 na conferência; cautela retirada da 0.13 sem mudança; a suíte barrou a primeira versão ("preciso" → "quero"); regra só na modalidade evidencial (`5bd7601`) |
| F3 | P1 | A7, parte 3: edições que o planner propõe em 37 das 120 discussões, lidas com rubrica fixada antes | MEASURED_SMALL | 136 frases: 17 justificadas, 67 discutíveis, 38 injustificadas, 14 com risco de sentido; 38% abaixo do limiar, sem mudança; motivos que mais erram registrados |
| F4 | P0 | R9 nos corpora novos (falso alarme do `compare` em texto nunca visto) | FRESH_HOLDOUT | 566/566 e 625/626 no código congelado; a falta ("2D" → "9D") corrigida com teste vermelho (`e207048`), e as discussões de 2023 viram desenvolvimento; final 566/566 e 626/626 |
| F5 | P1 | atlas: cobertura além de um referente e do Centro-Sul | TESTED_LOCAL | ALiB QSL 101 nas 25 capitais e nas cinco regiões (Sanches; Razky 2021, CC BY 4.0); capital como nível próprio; `regional check` lê o referente novo (`fbc0822`) |
| H1 | — | revisão humana cega (critérios 1–3 da 1.0) | BLOCKED (pessoas) | pacote pronto em `../v012-integral-evidence/v014-c2/` |
| H2 | — | holdout independente | BLOCKED (pessoas) | precisa de textos escolhidos fora da equipe; o F4 não o substitui |
| H3 | — | B4 condensação; B9 Codex e Gemini | BLOCKED (medição; hosts) | herdado da v0.14 |
| H4 | — | issues externas: Engine #11/#12, Assertiva #18 | DONE | as três fechadas pelos mantenedores em 21/12/2026 |
| E1 | P0 | qualificação final, CI manual, merge; candidata se houver mudança de produto | DONE | PR #14; CI manual #139 (50925876890) em `47c9710`, 8/8; merge `c86acb4`; tag `v0.15.0rc1` e pré-lançamento |

## Encerramento (21/12/2026)

Rodada encerrada dentro do mandato autônomo. Resultado: candidata `0.15.0rc1`, não a 1.0 estável.

| Item | Estado final |
|---|---|
| Merge | PR #14 → `main` `c86acb4`; diferença para a cabeça conferida pela CI manual #139 (8/8, `47c9710`) só em caminhos de evidência (`ci_evidence`: PASS, `evidence_only`) |
| Tag e release | tag anotada `v0.15.0rc1` em `c86acb4`; [pre-release](https://github.com/Soturine/VozNativa/releases/tag/v0.15.0rc1); Latest continua `v0.10.0`; sem PyPI |
| Branches e PRs | branch da rodada apagada (remota e local); só `main` no GitHub; worktree congelada `../v015-frozen` removida |
| Ponto qualificado | a tag `v0.15.0rc1`. Depois dela a `main` recebe só este registro; a próxima release precisa de CI própria |
| Fora do escopo, intocado | worktrees antigas em `../v0105-work/` e a da ferramenta Kilo; evidência em `../v012-integral-evidence/` |

Pendências herdadas pela próxima rodada:

1. **Revisão humana cega** e **holdout independente** (H1, H2): continuam dependendo de pessoas de fora da equipe.
2. **Falsos alarmes do F1 em texto publicado**, registrados sem correção pela regra congelada: sintagma inglês depois de artigo, símbolo químico "Na na", latim "os loci", "impactos diversos sobre", clítico + verbo. Corrigir em desenvolvimento e conferir num conjunto novo.
3. **Plural nas notícias novas** (29/40, abaixo do intervalo de desenvolvimento): entender a queda antes de prometer a taxa.
4. **Motivos do planner que mais erram no F3** (cadeia nominal 22/27, tríade 10/12, promocional 6/6, oralidade "TB" 10/10, anglicismo "log" 3/3, pt_pt 3/3): o total ficou abaixo do limiar, mas cada motivo pode ser corrigido sozinho.
5. **B4** (condensação) e **B9** (Codex e Gemini): herdados sem mudança.

## Log

- 21/12/2026: F0. Rodada aberta a partir de `main` `d6dddd4`. Limpeza de `%TEMP%` autorizada pelo mantenedor: 4,8 GB liberados; ferramentas do rascunho copiadas para `../v012-integral-evidence/tools/`.
- 21/12/2026: F4 e F1 no código congelado (cópia de trabalho em `8c673a3`). F2 em desenvolvimento, mudança `5bd7601`, conferência uma vez. F3 lido. F5 `fbc0822`. Falta do F4 corrigida (`e207048`). Campanha final nos seis corpora sem linha perdida; suíte 1768. Evidência selada em `../v012-integral-evidence/v015-*`.
- 21/12/2026: E1. PR #14 aberta; CI manual #139 em `47c9710`, 8/8; registrada em `evals/qualification/external.json`. Issues externas Engine #11 e #12 e Assertiva #18 fechadas pelos mantenedores em 21/12.
- 21/12/2026: merge `c86acb4` (PR #14); tag `v0.15.0rc1` e pre-release; branch e worktree congelada removidas; seção "Encerramento" registrada.

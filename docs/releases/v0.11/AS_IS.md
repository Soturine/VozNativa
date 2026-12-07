# AS_IS da v0.11.0 (CP0, 07/12/2026)

Inventário do que foi lido nesta rodada, sobre a revisão `8e6fa11` (`dev/v0.10.5` `52395e1` + merges dos PRs #5 e #6). "Integral" significa o arquivo inteiro lido nesta sessão; "parcial", o intervalo indicado; "não lido", fora do que esta rodada abriu.

## Leitura

| Caminho | Cobertura | Conclusão |
|---|---|---|
| `docs/releases/v0.10.5/PLAN.md` | integral | R1–R18 congelados; regra de decisão; orçamento US$ 10 |
| `docs/releases/v0.10.5/GAP_REGISTER.md` | integral | GAP-01…30 e HARNESS-01…06; abertos: 01 (PARTIAL), 16, 17 (PARTIAL), 18 (ACCEPTED_RISK), 23 |
| `docs/releases/v0.10.5/RELEASE_QUALIFICATION.md` | integral | R15 PARTIAL e R17 BLOCKED só por integração; externos NOT_RUN |
| `docs/releases/v0.10.5/EXECUTION_STATE.md` | integral | histórico de CPs, desvios de processo registrados |
| `docs/releases/v0.10.5/FIRE_TRIAL_RESULTS.md` | integral | números de partida (seção 2.1 do prompt) conferidos contra este arquivo |
| `ECOSYSTEM_EVOLUTION_PROPOSAL.md`, `ECOSYSTEM_RESEARCH_TRACEABILITY.md` (PR #5) | integral | VN-E01–E10 e protocolo compartilhado |
| `docs/research/LINGUISTIC_INTELLIGENCE_MASTER_PLAN.md`, `..._TRACEABILITY.md` (PR #6) | integral | VN-L01–L35, T01–T35, S01–S15, CP0–CP15, Q01–Q13 |
| `SKILL.md` | integral | fluxo mínimo plan→candidata→compare→HTML; juízo de arquivo não aprova (D-03) |
| `voznativa/diagnose.py` | integral (linhas 1–506) | estados ERROR_CONFIRMED…NO_CHANGE_EXPECTED já existem; sem regra para "nós + 3ª singular" |
| `voznativa/engine.py` | parcial (346–485, 925–944) | cada tentativa registra estado e códigos, mas não severidade, mensagem, motivo do juiz nem quem rejeitou (base do V105-GAP-23) |
| `voznativa/corpus/policy.py` | parcial (1–80 e assinaturas) | operações, estados e permissões para corpora públicos; sem contrato de corpus privado |
| `voznativa/providers.py`, `config.py` | parcial (grep) | `--provider-env inherit` padrão; aviso promete `minimal` na 0.11 |
| `ROADMAP.md` | parcial (cabeçalhos e itens abertos) | itens herdados para a 0.11 confirmados |
| `docs/README.md` | parcial (1–40) | índice por público; inventário de documentos na v0.8 |
| `scripts/detector_bench.py` | parcial (grep) | sem `--allow-upload` todo item fica `LIVE_NOT_RUN` |
| `scripts/v0105_build_corpus.py` | parcial (255–311) | texto do corpus fica fora do Git; só o manifesto com hash é versionado |

**Não lidos nesta etapa** (abertos conforme cada CP precisar): `compare.py` (1.673 linhas), `cli.py`, `router.py`, `planner.py`, `regional.py`, `profile.py`/`drift.py` por inteiro, `docs/releases/v0.10/*`, guias em `docs/guide/`, o Observatory, os harness `v0105_*` por inteiro, `README.md` inteiro, `CHANGELOG.md`. Nenhuma afirmação desta rodada sobre eles se apoia em leitura que não foi feita.

## Ambiente observado

| Item | Valor |
|---|---|
| SO | Windows 11 Pro 10.0.26300; Git Bash e PowerShell 5.1 |
| Python | 3.12.10; PyYAML 6.0.3; pypdf 6.18.1 |
| Hosts | Claude Code 2.1.317; Codex CLI 0.170.0 (login ChatGPT); Gemini CLI ausente; Ollama ausente |
| Documentos | Microsoft Word instalado (`WINWORD.EXE`); LibreOffice e Pandoc ausentes |
| Identidade Git | nome e e-mail locais do mantenedor (e-mail noreply do GitHub); nenhuma variável `GIT_AUTHOR_*`/`GIT_COMMITTER_*` no ambiente |
| Corpus da v0.10.5 | o texto (fora do Git por desenho) não está nesta máquina; só o manifesto com hash. Partes públicas podem ser reconstruídas por `scripts/v0105_build_corpus.py` |

## Linha de base

| Medida | Resultado em `8e6fa11` |
|---|---|
| Suíte completa `python -m unittest discover -s evals -p "test_*.py"` | **1.188 testes, OK, 2 pulados**, 191,6 s |
| Casos congelados de diagnóstico (`scripts/v011_diagnose_cases.py`) | **20/22**; 0 `ERROR_CONFIRMED` falso; 2 faltas (D08, D09: concordância "nós vai" não reconhecida) |

## Números de partida (reportados pela v0.10.5, não medidos aqui)

427 textos PT-BR reais; 1.632 perturbações offline; 288 execuções live; mudanças de sentido sem sinal 46→7; falsos alarmes benignos 10→1; edições indevidas da Skill 7→2; edições faltantes do engine 9→4; ativação espontânea 13/36→28/36. Valem para aquela campanha e aquele corpus. A Skill **não** mostrou ganho de qualidade editorial (GAP-16); o juiz era do mesmo fornecedor; humano, holdout de terceiro, outro fornecedor e modelo local ficaram NOT_RUN. `unknown` em 260/427 é abstenção, não 260 erros (GAP-18).

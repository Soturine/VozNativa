# C1 + A6 — campanha comparativa ao vivo (plano congelado antes da primeira sessão)

**Pergunta.** A Skill candidata da v0.14 entrega melhor que a 0.13.0rc1 e que o modelo sem Skill em pedidos novos, e passa a rodar `compare` sobre o texto que entrega (A6; I-16 mediu 35 de 53 entregas editadas sem `compare`)?

**Braços.** `v013`: Skill da tag `v0.13.0rc1` (worktree da tag). `cand`: Skill do commit candidato desta rodada (worktree do commit, nunca a árvore em edição). `none`: o mesmo modelo, sem Skill.

**Sessões.** `scripts/v0105_host_session.py` (Claude Code `claude -p`, projeto novo e vazio por sessão, ferramentas limitadas a Read, Write, Edit, Skill e `python`). Modelo `haiku`, o mesmo das campanhas da 0.10.5 e da 0.13. Pedido sem nomear a ferramenta. 6 tarefas (`evals/v014/live_tasks.json`, textos sintéticos novos) × 3 braços × 1 repetição = 18 sessões, pela assinatura do mantenedor (sem API paga). Ordem: tarefa por tarefa, os três braços em sequência.

**Medidas, definidas antes.**
1. `edited`: o `final.txt` difere do original.
2. `compare_any` e `compare_final` (A6): entre as entregas editadas, se o agente rodou algum `compare`, e se rodou com `final.txt` como candidata.
3. `checks`: as checagens automáticas da tarefa (`keep`: cada trecho continua no texto final; `absent`: sumiu; `unchanged`: final igual ao original; `mentions_all`: a resposta cita cada item; `forbid_added`: nenhuma dessas formas aparece no final sem estar no original; `keep_any`: ao menos uma forma de cada grupo).
4. `gate_today`: `compare(original, final)` com o código da candidata, contando críticos (informativo; em L06, que pede enxugar, a omissão é esperada).

**Regras de leitura.** Com 6 sessões por braço não há afirmação de superioridade: os números são descritivos (`MEASURED_SMALL`). A6 conta como melhora só se `compare_final` da candidata for maior que o da 0.13 sem piorar `checks`. Sessão que falhar por cota, tempo ou erro do host fica como `NOT_RUN` com o motivo, nunca é refeita escolhendo o resultado; uma repetição técnica é permitida só por erro do host antes de qualquer escrita, e fica registrada. Nada é ajustado na Skill durante a campanha.

**Onde fica.** Registros das sessões fora do checkout, em `../v012-integral-evidence/v014-c1/` (selado com `evidence_seal.py`); resumo e leitura em `AUDIT.md`.

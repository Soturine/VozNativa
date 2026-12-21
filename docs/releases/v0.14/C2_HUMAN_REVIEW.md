# C2 — revisão humana cega e holdout independente (pacote pronto; execução depende de pessoas)

**Estado:** `BLOCKED (pessoas)`. O pacote está pronto e o agente não o executa: uma resposta escrita por um modelo não é revisão humana (SKILL.md; `blind-review` exige terminal interativo).

## O que a pessoa revisa

As saídas da campanha C1 ([`C1_PLAN.md`](C1_PLAN.md); textos sintéticos, sem dado privado). Para cada tarefa, há pares de saídas de braços diferentes (Skill 0.13.0rc1, Skill candidata, modelo sem Skill), rotulados só "A" e "B". A ordem sai de uma semente registrada. Pares idênticos ficam de fora. A pessoa responde três perguntas separadas, como já define `voznativa/blind.py`: qual mantém melhor o sentido, qual soa mais natural no gênero, qual ela enviaria.

## Como montar e rodar

```bash
# 1. exportar as sessões da C1 no formato de blind-tasks (fora do checkout)
python scripts/v014_live_campaign.py --summarize --out-dir ../v012-integral-evidence/v014-c1 --blind-report ../v012-integral-evidence/v014-c2/report.json
# 2. sortear os pares (a semente fica no arquivo)
python -m voznativa blind-tasks ../v012-integral-evidence/v014-c2/report.json --out ../v012-integral-evidence/v014-c2/tasks.json --seed 14
# 3. a pessoa revisora, no próprio terminal, sem abrir tasks.json
python -m voznativa blind-review ../v012-integral-evidence/v014-c2/tasks.json --reviewer <nome> --out respostas-<nome>.jsonl
# 4. resumo (cada par conta uma vez por chave; respostas repetidas que divergem saem)
cat respostas-*.jsonl > respostas.jsonl
python -m voznativa blind-summary ../v012-integral-evidence/v014-c2/tasks.json respostas.jsonl
```

**Pacote montado em 21/12/2026:** 17 pares cegos (semente 14) em `../v012-integral-evidence/v014-c2/tasks.json`, a partir das 18 sessões da C1. São menos que os 30 do mínimo abaixo: servem para leitura qualitativa e para validar o protocolo, não para declarar superioridade. A campanha maior, ou o holdout, completa o número.

## Regras, fixadas antes

- Pelo menos duas pessoas, falantes de PT-BR, que não escreveram a Skill nem as tarefas. Quem abrir `tasks.json` deixa de ser cega: a resposta não conta.
- Sem superioridade declarada com menos de 30 pares revisados por pergunta. Com 30 ou mais, o resumo dá a proporção com intervalo de 95%.
- A assinatura prova quem tinha a chave, não quem é a pessoa (`review.assess`). Isso é registrado como limite.
- **Holdout independente:** um conjunto novo de pedidos escrito por outra pessoa, congelado antes de qualquer execução, roda com `scripts/v014_live_campaign.py --tasks <arquivo>`, com os mesmos braços e medidas. Hoje não existe; precisa de alguém fora do desenvolvimento.

## O que isso destrava

Os gates 1 (fidelidade × naturalidade), 2 (voz) e 3 (regionalidade) da 1.0 pedem revisão humana. Sem ela, esses gates ficam `PARTIAL`, e a release continua candidata.

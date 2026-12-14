# Qualificação da v0.12.0

> **Em andamento (VN12-CP3/CP4).** Este arquivo recebe a decisão, a matriz por SHA e os resultados no VN12-CP6. Até lá nenhum critério está declarado. Critérios congelados em [`PLAN.md`](PLAN.md).

## Evidências já registradas

| Critério | Evidência | Estado provisório |
|---|---|---|
| D2 (Word real) | `scripts/v012_word_check.py`: original escrito pelo próprio Word (comentário, nota, tabela, cabeçalho, revisão); cópia editada pelo VozNativa aberta só leitura, sem reparo | PASS observado em Word 16 em 14/12/2026 ([`word_check.json`](word_check.json)); controle negativo: o Word recusou o pacote sintético incompleto dos testes unitários |
| D1–D6 (testes) | `evals/test_v012_documents.py` (21 testes, vermelhos antes); mutação dirigida: 9 de 9 mutantes dos guards novos mortos | a confirmar no CP6 na revisão final |

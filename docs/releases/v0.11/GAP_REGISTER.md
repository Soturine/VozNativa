# Registro de gaps da v0.11.0

Gaps herdados da v0.10.5 mantêm o ID original (ver [`TRACEABILITY.md`](TRACEABILITY.md#gaps-herdados-da-v0105-ids-completos)). Gaps novos desta rodada usam `V011-GAP-nn`. Cada correção exige reprodução antes, teste vermelho, controle negativo e replay quando houver dado real.

| ID | Gap | Instrumento | Reprodução | Sev. | Estado |
|---|---|---|---|---|---|
| V011-GAP-01 | Concordância "nós + 3ª pessoa do singular" ("Nós vai entregar") não é reconhecida em nenhum registro: nem erro em texto formal, nem variante em conversa informal | casos congelados do CP0 (D08, D09) | `python scripts/v011_diagnose_cases.py` | P2 | REPRODUCED |

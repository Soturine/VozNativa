# Auditoria incremental — v0.14

Achados, medições e decisões desta rodada, na ordem em que aconteceram. Fila e estados em [EXECUTION_STATE.md](EXECUTION_STATE.md).

## A1 — o harness de qualificação do juiz só declara sucesso do que mediu

**Defeito reproduzido** no script da 0.13.0rc1 (`scripts/v013_judge_qualification.py`), com juiz simulado (nenhum modelo chamado), em `evals/test_v014_judge_harness_contract.py`: 12 testes vermelhos antes da correção.

- Saía 0 sempre que não havia falso aceite, inclusive num arquivo em que todas as chamadas falharam ou metade da amostra faltava.
- A retomada olhava só `(id, rep)`: um mesmo arquivo podia misturar juízes, relações ou textos de pares diferentes.
- Os registros não guardavam hash do par julgado, embora a documentação dissesse que sim.
- Um rótulo trocado depois da execução reescrevia em silêncio os desfechos antigos.

**Contrato novo.** Cada registro leva o instrumento (comando do juiz, relação, hash do arquivo de pares, versão do engine, repetições) e o sha256 do par. Um arquivo tem um instrumento só; retomar com outro é recusado (exit 3), sem tocar o arquivo. Erro de provedor é repetido até `--max-attempts` (padrão 2), e a última tentativa decide. O resumo declara `COMPLETE`, `INCOMPLETE` (linhas faltando, com a lista), `PROVIDER_ERROR`, `INVALID` (instrumentos misturados, id desconhecido, par alterado) ou `LEGACY_UNVERIFIED` (registro anterior ao contrato), com intervalo de Wilson de 95% nas taxas. Exit 0 só para `COMPLETE` sem falso aceite; 1 para falso aceite; 3 para o que não foi medido. Um rótulo refeito por auditoria continua valendo, mas o resumo lista os ids refeitos e as contagens como foram rodadas.

**O que não muda.** Os resultados da I-03 e da I-15 ficam como foram registrados na 0.13. Os registros brutos dessas campanhas se perderam numa limpeza de disco (ver A3); este contrato não pode verificá-los de novo, e nenhuma reexecução nova será apresentada como a observação antiga. O script que monta os pares de texto real (`scripts/experiments/v013_real_text_judge.py`) só gera o arquivo de pares; as campanhas passam pelo harness corrigido.

## A4 — sem fonte registrada não é "não se aplica"

**Defeito reproduzido** (`evals/test_v014_standards_not_found.py`, 5 testes vermelhos na 0.13.0rc1): `standards.resolve` respondia `NOT_APPLICABLE` para qualquer tipo de documento que o registro não conhecia (dissertação, artigo científico pela ABNT), o que se lê como "nenhuma norma vale". O registro tem duas fontes (Enem); o silêncio dele não diz nada sobre as obrigações do documento.

**Correção, aditiva.** Decisão nova `NOT_FOUND`, com o próximo passo no motivo (procurar o guia oficial do destino ou pedir a norma ao usuário). `NOT_APPLICABLE` continua só quando há fonte registrada para o tipo de documento que rege outro ano de evento, e o motivo lista os anos. O rubric não lê `NOT_FOUND` como conformidade (nenhum critério). O exit code do `standards resolve` continua 2 para as duas. Teste de vocabulário (`DECISIONS` igual ao que `resolve` emite) atualizado com o caso novo. Nenhuma norma ABNT foi registrada por presunção.

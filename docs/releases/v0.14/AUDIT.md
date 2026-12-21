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

## A2 — fala omitida em diálogo longo (I-15, ft-0235)

**Defeito reproduzido com texto sintético análogo** (`evals/test_v014_aligned_omission.py`, vermelho na 0.13.0rc1 conferido num worktree de `origin/main`): a cobertura só acusava uma frase omitida quando as vizinhas mantidas eram encontradas por igualdade de conjunto de radicais, e em diálogo com falas repetidas ("Sim." "Não sei." "Entendi.") a vizinha casava com outra ocorrência e a omissão sumia. Vermelhos: fala repetida em diálogo, depoimento, artigo, e omitir cada fala de um diálogo uma a uma. Já verdes antes: fala quase repetida, roteiro, truncamento, movimento.

**Correção.** `_aligned_drops` alinha as frases da fonte e da candidata em ordem (SequenceMatcher sem autojunk; blocos substituídos pareados por Jaccard ≥ 0,5). Uma sequência de até 3 frases sem par, cujas vizinhas pareadas estão adjacentes na candidata (ou que encosta numa borda: truncamento), é omissão, salvo se a frase foi movida (igual ou semelhante a uma frase livre da candidata) ou fundida numa vizinha **que a candidata reescreveu** (contém ≥ 70% dos radicais). Controles verdes: refluxo de linhas, mover uma fala, fundir duas frases, polimento leve.

**Regressão achada e corrigida antes do commit.** A primeira versão aceitava "fundida na vizinha" mesmo quando a vizinha estava intacta; na campanha offline isso calou uma omissão real em news-0060 (557 → 556). A condição exige agora que a vizinha tenha sido reescrita; teste de regressão com frase gêmea.

**R9 offline, mesmo protocolo e corpora da 0.13** (`../v012-integral-evidence/v014-a2b/`, selado): principal 1629/1632 (0.13: 1627; +2 `sentence_deleted` acusados, 0 alarme falso novo); notícia 557/557 (=); literário 595/598 (=, nenhuma linha mudou); científico 644/644 (=). As 3 falhas restantes do principal e as 3 do literário são as mesmas da 0.13.

**Limite.** Continua heurística de alinhamento: omissão de mais de 3 frases seguidas no meio do texto é tratada como reescrita de trecho (o juiz e a leitura humana continuam necessários), e frase omitida que tem gêmea livre na candidata é lida como movida.

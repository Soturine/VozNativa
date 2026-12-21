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

## C1 + A6 — campanha comparativa ao vivo

Plano congelado antes da primeira sessão em [`C1_PLAN.md`](C1_PLAN.md) (commit `256ca51`). 18 sessões reais do Claude Code (`claude -p`, `haiku`, pela assinatura), 6 tarefas sintéticas novas × 3 braços, uma repetição; registros selados em `../v012-integral-evidence/v014-c1/`. Nenhuma sessão `NOT_RUN`. Candidata medida: `ec84947`.

| Medida (congelada) | v0.13.0rc1 | candidata | sem Skill |
|---|---|---|---|
| Skill acionada | 5/6 | 5/6 | — |
| Entregas editadas | 3 | 3 | 4 |
| `compare` rodado nas editadas | 3/3 | 3/3 | 0/4 |
| `compare` com `final.txt` como candidata | 2/3 | 0/3 | 0/4 |
| Checagens das tarefas | 25/26 | 23/23 (+ L05 sem `final.txt`) | 23/26 |
| Críticos do gate de hoje no par entregue | 0 | 0 | 0 |

**Leitura (descritiva, `MEASURED_SMALL`).** Nenhuma superioridade em nenhum sentido com 6 sessões por braço.
- **A6:** pela medida congelada, a candidata ficou pior (0/3 contra 2/3). A causa é a forma da medida: a candidata compara `candidata.txt` e depois grava o mesmo arquivo como `final.txt`. A conferência posterior, rotulada como tal, comparou os arquivos das sessões. Nas duas Skills o texto entregue é idêntico ao comparado em 3 de 3 entregas editadas; sem Skill, em nenhuma. O 66% de entregas sem `compare` da I-16 (Skills 0.10.x) não aparece neste conjunto. A6 fica `MEASURED_SMALL`, sem ganho demonstrado.
- **Regional (L04):** o modelo sem Skill trocou "menino" por "piá" e acrescentou "né", atribuindo-os a Curitiba sem fonte. As duas Skills não mudaram nada, mas a candidata o fez pelo motivo errado. Ela seguiu a regra antiga ("só com Regional Evidence Pack"), não achou pack e nunca consultou o atlas, que tem dado do ALiB para o Paraná. **Achado de produto**, corrigido em `b2a6a29`: o `regional check --region` passa a trazer o bloco `atlas`, e a regra do SKILL.md nomeia as duas fontes de evidência.
- **Modelo do destino (L05):** nenhuma Skill foi acionada para conferir um resumo contra as instruções da Alfa. Os três braços tentaram a web, que foi negada, e não deram veredito, o que é honesto. **Achado:** a descrição da Skill não cobria esse pedido. Corrigido em `b2a6a29`; o caminho pelo registro foi corrigido em `8228e44` e `203981f`.

**Reexecuções depois das correções** (fora da campanha, rotuladas, uma sessão cada; `v014-c1-postfix*`):
- **L04 em `b2a6a29`:** o agente leu o bloco `atlas` e relatou o quase empate na amostra (menino 29,5%, piá 29,4%, guri 27,1%). Manteve a forma do autor e chamou a troca de estereótipo sem evidência.
- **L05 em `8228e44`:** o agente rodou `standards list` e `rubric` e relatou as três violações (resumo com 54 palavras, sete palavras-chave, falta do abstract em inglês), sem reescrever nada; checagens 3/3. Ele procurou `standards show`, que não existia; o comando foi acrescentado (`203981f`).

**Limites.** O modelo é um só (`haiku`), há uma repetição por tarefa, as checagens são automáticas e grosseiras, e não houve juiz cego nem pessoas. As reexecuções pós-correção são uma sessão cada e não substituem a campanha.

## D1 — dogfood: Derivanta Engine e Assertiva sobre a candidata

Clones próprios dos dois repositórios (Engine `6f4c50a`, Assertiva `52f553c`) e venvs próprios em `../v012-integral-evidence/v014-dogfood/`. As pastas locais do mantenedor não foram tocadas, e nada mudou nos dois repositórios.

**Engine** (`inspect --maintainability` na mesma pasta física, na 0.13.0rc1 e na candidata `ec84947`; `compare`: `COMPARABLE`, 293 persistentes, 13 novos, 1 ausente).
- Duas duplicações de tabela introduzidas nesta rodada, as duas reais: `atlas.EVIDENCE` repetia `temporal.EVIDENCE`, e o manifesto do `profile` repetia `profile.STRATA`. Corrigidas com um dono só (`37e4972`).
- Os outros 11 achados novos são notas de complexidade (INFO) em funções novas, mantidas.
- Comparar duas pastas diferentes dá `DIFFERENT_TARGET`, que é correto.

**Assertiva** (`audit --execute`, suíte nativa completa com o interpretador do projeto, na candidata `37e4972`).
- `NATIVE_TESTS_FAILING`: **regressão real da A2**, que a suíte focal não pegou. `test_v011_short_sentence_dropped::test_control_a_paraphrase_of_the_neighbours_is_not_reported`: quando a candidata parafraseia as duas vizinhas, uma frase curta ausente passava a ser acusada como omissão. Para frase curta demais para ser achada pelas palavras, a única evidência válida é a das vizinhas mantidas palavra por palavra (V011-GAP-27). Corrigida antes do merge (`_aligned_drops` informa se a sequência está entre vizinhas literais). R9 rodado de novo (`v014-a2c`), idêntico.
- `ARTIFACT_QUALIFICATION_FAILED`: ambiente. O venv do projeto não tinha `setuptools`, e o isolamento de build está desligado nesta máquina. O wheel foi conferido à parte num venv limpo (B9). A segunda execução foi feita com `setuptools` no venv.

**Issues de retorno conferidas:** Engine [#11](https://github.com/Soturine/Derivanta-Engine/issues/11) e [#12](https://github.com/Soturine/Derivanta-Engine/issues/12), Assertiva [#18](https://github.com/Soturine/Assertiva/issues/18). As três continuam abertas e não foram mexidas nesta rodada.

**Lição.** A suíte completa precisa rodar antes de cada commit que muda o `compare`, não só no fim. Aqui, quem pegou a regressão foi o dogfood.

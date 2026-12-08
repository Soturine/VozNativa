# Estado de execução da v0.11.0

> **Fechamento (08/12/2026).** Escopo congelado pelo mantenedor; a rodada fecha como `0.11.0rc1` (release candidate). Decisão, matriz final e pendências classificadas em [`RELEASE_QUALIFICATION.md`](RELEASE_QUALIFICATION.md); a seção "Próximo passo" abaixo é histórico e o que ficou aberto foi para o backlog da v0.12. CI final: run 48116220925 falhou (verificação de revisão assinada, corrigida em `b30fa06`); run 48119517278 em `b30fa06` 8/8.

> Documento de retomada. Quem continuar esta rodada começa por `git fetch --prune`, `git switch dev/v0.11.0` e a seção "Próximo passo".

## Ponto de partida (CP0, conferido ao vivo em 07/12/2026)

| Item | Valor |
|---|---|
| `main` | `e274379` (v0.10.0, CI #132 8/8) |
| PR #4 | `52395e1`, aberto; integração pendente de ação do mantenedor |
| PRs #5/#6 | `97c9650`/`55014e1`, drafts; incorporados por merge na `dev/v0.11.0` |
| Base de trabalho | `8e6fa11` (`dev/v0.11.0`) |
| Suíte na base | 1.188 OK, 2 pulados |

## Checkpoints

| CP | Estado | Commit | Evidência |
|---|---|---|---|
| CP0 reconciliação | concluído | `f9b54d8` | `PLAN.md` (Q01–Q13 e orçamento congelados), `TRACEABILITY.md` (alocação de todos os IDs), `AS_IS.md`, `evals/v011/diagnose_cases.json` congelado (sha256 `c1c3d979…`) |
| CP2 corpus privado (contrato) | implementado, testado localmente | (lote local) | `voznativa/corpus/private.py`, 22 testes; nenhum corpus privado usado |
| CP5 linguística determinística | parcial | (lote local) | `nos_agreement` (casos 22/22), correferência (`V011-GAP-03`), `plan --mode` (causa do V105-GAP-16) |
| CP6 registro por tentativa | registro concluído; comportamento OPEN | (lote local) | `decision`/`issues`/`judge_reasons` por tentativa; harness grava `attempts` |
| CP13 `provider-env minimal` | concluído | (lote local) | padrão trocado, migração documentada |
| CP8 campanha de desenvolvimento | concluída | `2c265ac` | T01–T12 × 2, 5 braços, juiz Codex cego com âncoras e duas ordens; ablações T01/T06/T07; `AUDIT.md` |
| Auditoria A-02 (precisão do gate) | medida e implementada | `daf0dab`, `2c265ac` | 711 alertas rotulados; alertas `major` viram perguntas ao juiz |
| A-11 negação crítica | implementada | `db58957` | críticos de negação 15 → 0 sem perder violação; flips plantados 72 → 81 de 112 |
| CP9 campanha prospectiva interna | concluída (1ª rodada) | `f135468` | P01–P10 × 2, 6 braços; achados A-12, A-17, A-18 |
| A-12 PROOFREAD delega erro confirmado | implementada | `55a482f` | P10 |
| A-17 juiz recebe o pedido | implementada | `0c3f164` | P08; reexecução dos braços do engine em andamento |
| Qualificação do juiz por controles | concluída | `df96e8d` | 37/38 violações plantadas, metamórfico 10/10, repetição 0,07–0,30 |
| CP11 dogfood | parcial | `3e59ff0`, `f135468` | Assertiva estático e com execução (cobertura medida), Derivanta Engine `inspect`, Framework aplicado ao juiz; gaps registrados upstream (Assertiva#18, Derivanta#20); triagem no ledger do Engine; VozNativa sobre os docs do Assertiva/Derivanta ainda não |
| A-19 span por forma | implementada e revista | `261f2be`, `e6d36f2` | aspas, numeral, sigla, grafia; revisão por contraste ("Não, espere") |
| A-20 cobertura `corpus/prepare`/`verify` | implementada | `261f2be` | 19 testes, 7 mutantes mortos |
| A-21 instrumento de replay | implementado | `5c24d84` | impressão digital estável, reconstrução 120/120, controle negativo |
| A-22 papel do "não"; acento em citação | implementado | `e6d36f2` | `negation_role_changed`, `quote_form_changed` |
| A-23 omissão autorizada | implementada e qualificada | `bf834e3`, `102af54` | contrato de modo + trecho citado + texto mais curto; controles reais 0 aceitação falsa em 24 |
| A-24 pedido lido pelo redator | implementado | `bf834e3` | P01; `pedido` como texto livre |
| A-25 testes herdados (varredura) | parcial | `102af54` | cegamento aleatório agora testado; varredura de oráculos fracos |
| Prospectiva 2 (P11–P15) | executada e julgada (40 + 10 execuções) | `a5d5140` | autores e obras novos; não é holdout independente; achou A-26 e A-29 |
| Reexecução do engine `v011m` (P01–P10) | executada e julgada (36 execuções) | `102af54` | regressão: com juiz pedido 2,31 → 2,75 e 0% de erro crítico; sem juiz 17% → 31% em saídas `needs_review` |
| A-26 condensação pedida | implementada e qualificada | `13b342b`, `4928243` | V011-GAP-22; controle plantado 91 → 89 (só citações retiradas); P11 reexecutado: as tentativas chegam ao juiz, que as rejeita por mudanças reais |
| A-27 bateria de mutantes críticos | refeita válida; v3 no `13b342b` | `3071cc9`, `1aa47db` | a primeira foi inválida (ambiente); 6/7 mortos, o sobrevivente virou V011-GAP-23; v3: 12/12 mortos por teste pertinente |
| A-28 JSON do juiz | corrigido | `e161c4c` | objeto único; dois objetos recusados |
| A-29 movimento só de limite | implementado | `13b342b`, `4928243` | V011-GAP-24; 509 saídas reais: muda só as 6 de P13; P13 reexecutado: engine edita com fidelidade 5/5, com juiz aceito 2/2 |
| V011-GAP-25 pedido longo | corrigido | `e781e91` | limite próprio do texto livre (2000); pedido explícito ilegível encerra o comando (64) em vez de sumir |
| Autoridade dos sinais críticos (ponto 4) | medida com rótulos novos | `0eecbd1` | 51/51 candidatas rotuladas sem teto; crítico fora de condensação: só as 7 quebradas plantadas (7/7 violação); em condensação 0 violação em 76 ocorrências de `span_missing` (12 saídas, P11 e P14; corrigido de "0/78", que somava 2 movimentos da quebrada de P13), e com `omission_allowed` P14 (prospectiva interna fora da regra, não holdout independente) deixa 4 ocorrências críticas aceitáveis em 3 saídas (V011-GAP-26, aberto); quebrada de P13 reprovava pelo motivo errado (V011-GAP-27, corrigido); modalidade sem crítico na amostra, decisão aberta |
| Ancoragem da hipótese do verificador | medida | `13b342b` | 2 juízes × 3 condições × 8 casos × 2: sem ancoragem, sem ganho mensurável |
| Reconciliação 76 × 78 | corrigida | `f2f8e04` | contagem por ocorrência, candidata e tarefa; "78" somava 2 movimentos da quebrada de P13; P14 descrita como prospectiva interna, não holdout independente |
| V011-GAP-27 frase curta suprimida | corrigido | `91e99f7` | frase interna de 3+ palavras ausente com vizinhas adjacentes vira `sentence_dropped`; 0 mudança nas 220 saídas reais |
| V011-GAP-28 privacidade dos registros | corrigido; exposição histórica registrada | `a9c31d1`, `5d4604b` | comandos sem caminho absoluto sempre; 5 logs e 6 JSONs da Assertiva saneados com hash do original; `PRIVACY_EXPOSURE.md` (opções de remediação, decisão do mantenedor) |
| V011-GAP-13 registro desconhecido | corrigido | `4f15db7` | `register_state` (formal só declarado ou inferido com confiança); variante informal com registro desconhecido vira sugestão contextual; erro de escrita segue confirmado; das 27 tarefas só P09 muda, e a expectativa congelada dela é edição opcional |
| V011-GAP-29 pedido longo | corrigido | `b67aee8` | limite de 12 000 caracteres fundamentado e declarado; quebras de linha mantidas; `--request-file`; propagação testada até redator (várias unidades), `rewrite-prompt`, juiz e `--dry-run` |
| Leitura semântica dos testes herdados | concluída (113 de 113) | `3071cc9`, `5e5668c`, `2020ba7`, este commit | 113 arquivos de teste lidos (nenhum REMOVE); 1 tautologia real (`test_privacy`), 2 oráculos estreitos (`test_semantic_layer`, `test_v09_semantic_safeguards`), 1 braço negativo confundido (`test_v08_judge_relation`), 2 testes que passavam com a opção ignorada (`test_protected_terms`), 1 controle com fixture contraditória (`test_v0105_grounding_evidence`), 1 conferência num só sentido (`test_skill_contract`), 1 cabeçalho vencido; depois dos 46: 2 oráculos só de tipo/presença anotados (`test_voice_layer`, `test_v010_language_guard`) e V011-GAP-30 |
| V011-GAP-30 evidência pós-CI | corrigido | este commit | `docs/releases/v0.11/EXECUTION_STATE.md` e `RELEASE_QUALIFICATION.md` em `EVIDENCE_PATHS`; achado na leitura de `test_v08_evidence_paths` |
| V011-GAP-31 homógrafos dos marcadores | corrigido | `9131873` | ordinal, adjetivo "preciso" e particípio "salvo" pelo contexto gramatical; "prova"/"causa" refutados no corpus e mantidos como lacuna; 0 mudança nas 220 saídas reais |
| V011-GAP-32 contrato de condensação | qualificado em controles; efeito em tarefas reais pendente | este commit | codex 8/8 e 18/18, haiku 6/8 (7/8 post hoc) e 18/18 contra 4/8 e 3/8 do juiz anterior; nenhuma falsa aceitação; verificações de campo sem efeito medido; custo do juízo +25–29% |
| V011-GAP-33 leituras brasileiras na camada PT-BR | corrigido | este commit | "fixe" verbo, "RS" estado, "Pro" produto e "pô-lo" não são mais PT-PT nem oralidade; diferença nos 1.332 textos: só as 3 ocorrências erradas saem |
| Leitura semântica dos dados de produto | concluída (58 de 58) | este commit | IMPROVE em marcadores (GAP-31), camada PT-BR (GAP-33) e `kn-crase`; lacunas descritivas anotadas (advérbio em -mente, "foi massa") |
| V011-GAP-35 escala e metade de valores no gate | corrigido | este commit | "2 milhões" → "2 mil" e "um milhão e meio" → "um milhão" agora reprovam; "dois milhões", "2.000.000" e "1,5 milhão" deixam de reprovar; 0 mudança de chave em 48.822 spans de 879 textos reais |
| Conjunto prospectivo 3 (P16–P22) | medido | este commit | Skill v0.11 14/14 decisões, pedido 4,50, crítico 14% × Skill v0.10.5 14/14, 4,68, 7% (dentro do ruído, desfavorável); engine com juiz 6/14; detalhes e causas em AUDIT |
| V011-GAP-36 acréscimo de modalidade vira pergunta | corrigido por simplificação | este commit | regra de grafia descartada pelo adendo de rigidez; `mod-006` declarado como divergência |
| V011-GAP-37 valor da fonte repetido em outra forma | corrigido (generalização) | este commit | 0 mudança de status em 277 saídas |
| Adendo de rigidez (METHODOLOGY.md) | princípios incorporados | este commit | `docs/evaluation/METHODOLOGY.md`; autoauditoria das correções da v0.11 contra o adendo pendente |
| V011-GAP-34 bloco de condensação no redator (A/B) | medido, não adotado | este commit | Skill: pedido 4,50 × 3,80, crítico 5/10 × 6/10 (ruído); engine sem juiz: crítico 5,5/10 × 1/10; código revertido, resultado em A-33 |

## Regras da rodada

Identidade Git do mantenedor, sem coautoria de IA nem trailers; sem force push; sem reescrita de histórico; CI remota só no fechamento, por `workflow_dispatch`, no SHA qualificado; merge, tag e release só com autorização explícita; nenhum material privado em Git, logs, PR ou Observatory.

## Próximo passo

1. ~~Decisão de contrato pendente (P08 e agora P11):~~ decidido pelo contrato de condensação (V011-GAP-32): enfraquecer um detalhe nunca é autorizado por um pedido de resumo; o retorno ao redator diz isso. Texto original do item: detalhe "enfraquecido" numa condensação pedida exige a mesma justificativa de uma omissão? Registrado no AUDIT; não afrouxar a fidelidade por conta própria.
2. ~~Terceiro conjunto prospectivo~~ medido (AUDIT, "Campanha prospectiva interna 3"): Skill v0.11 não supera a v0.10.5 (dentro do ruído, desfavorável); engine com juiz 6/14. Próximo conjunto prospectivo novo só depois das simplificações abaixo, para medi-las fora da amostra.
3. P12/P14 (engine com juiz rejeita informalização e resumo para crianças por mudança de sentido real): investigar se o redator recebe o retorno do juiz de forma útil.
3a. ~~V011-GAP-34 A/B~~ medido (A-33): bloco não adotado. A divergência entre redator e juiz continua aberta; a variante sem licença de generalizar só em conjunto novo.
4. Testes herdados (113), dados de produto (58), benchmarks, `numerals`/`spans` (A-30) e `features` (A-34): lidos. Faltam a leitura completa dos prompts (redator e juiz), `corpus/prepare`, `corpus/verify` e `__main__`.
5. ~~Modalidade~~ decidida (A-31, opção c). Por simetria, rotular os 7 acréscimos críticos de negação que restam nas saídas reais e decidir se a taxonomia de V011-GAP-11 é substituída pela regra simples (autoauditoria). V011-GAP-26 (entidade derivada) espera textos novos.
6. P06 (Lei Áurea): entidade falsa por maiúscula antiga e grafia fora da chave; `IMPROVE` só com textos históricos novos rotulados.
7. A-18 (Skill v0.11 × v0.10.5): P01–P10 e P11–P15 apontam em direções opostas; mais repetições e ablação com e sem `--mode` antes de qualquer conclusão.
8. V011-GAP-13 corrigido em `4f15db7` (pedido do mantenedor).
8a. Adendo de rigidez: medir se os campos e verificações do contrato de condensação pagam o custo (+25–29% de tokens, nenhuma decisão mudada nos controles); reavaliar as listas de V011-GAP-31; avaliações de flexibilidade (respostas válidas múltiplas, não editar texto adequado, editar a fundo quando pedido) na qualificação; Assertiva e Derivanta sobre a rigidez dos próprios testes.
9. Piloto de voz (CP4), DOCX no Word (Q08), hosts (CP10), dogfood do VozNativa sobre os docs do Assertiva e do Derivanta (CP11), Observatory (CP12), desempenho e pacote (CP13), docs, README, ROADMAP, CHANGELOG e versão (CP14), qualificação e relatório final (CP15).
10. Pendências do mantenedor: remediação do histórico já publicado (opções em `PRIVACY_EXPOSURE.md`; os arquivos atuais foram saneados em `a9c31d1`); intake por PR na Assertiva (dispara o CI dela); autorização de merge, tag e release.

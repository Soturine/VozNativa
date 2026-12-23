# Auditoria da v0.22

O mantenedor abriu esta rodada em 23/12/2026 ("pode abrir a v0.22 com os padrões novos") e a ampliou no mesmo dia com as capacidades pendentes do mandato de consolidação. A primeira parte segue o [PLAN.md](PLAN.md) e a segunda, o [PLAN_CONSOLIDATION.md](PLAN_CONSOLIDATION.md). Cada um foi commitado antes da medida que governa.

O código congelado do diagnóstico é `da0410b`; o do estrato de fala é `b81548e`; o código novo, fixado numa worktree antes da conferência, é `1c5b552`. A evidência bruta (frases dos corpora, campanhas, registros) fica fora do repositório, em `../v012-integral-evidence/v022-*`, com selo de hashes.

## P1: nono conjunto de conferência

A regra foi commitada em `33f0ef7`, antes de qualquer download. Os manifestos estão em `evals/v022/`.

| Corpus | Fonte e regra | Itens | Sobreposição com conjuntos anteriores |
|---|---|---|---|
| `news-ninth` | Wikinotícias, `Categoria:Brasil`, semente 7, depois das 960 páginas da 0.13 à 0.21 | 120 | 0 páginas |
| `science-2016` | SciELO, janela de 2016, semente 11 | 120 | 0 pids, 0 DOIs |

É um holdout novo, mas escolhido pela própria equipe. Não é o holdout independente da 1.0.

## P3 e P4: diagnóstico (`f3477d0`)

**P3, crase.** "à regular participação" era lido como crase antes de infinitivo, e a correção **automática** tirava uma crase certa. Agora a palavra em -ar/-er/-ir depois de "à" é adjetivo quando a palavra seguinte é substantivo feminino pela grafia, e é nome próprio quando tem maiúscula no meio da frase ("à Guiomar"). "à partir" e "à retrogradar" continuam sendo erro.

**P4, clítico depois de "e", "mas" ou "ou".** "e os coloca na" e "e as transforma em" deixam de ser erro de concordância. A primeira tentativa perdeu dois erros de plural injetados. A segunda e última ficou **mais estreita do que o plano**: só valem as preposições de lugar e de destino, e palavras em -çõe/-sõe ficam fora.

## Qualificação no desenvolvimento

Medi o congelado contra o novo em dezenove corpora.
- **Erros injetados:** idênticos por tipo nos dezenove.
- **Sinais em texto publicado:** dez somem, todos falsos alarmes. Nenhum sinal novo apareceu.
- **R9:** nenhuma mudança de plano nem de resultado metamórfico em 2.495 linhas.

## P5: conferência única, código congelado (`da0410b`) contra o novo (`1c5b552`)

| Critério do plano | Resultado |
|---|---|
| 1 erros injetados | idênticos por tipo nos dois corpora |
| 2 sinais em texto publicado | idênticos nos dois códigos. Li os 6: 4 deslizes reais e 2 falsos alarmes. Os deslizes são "as última posições", "dores nas costa", "abaixo dos descrito por" e "0,5 mL de de HCl". Os falsos alarmes estão em "Padrões registrados" |
| 3 gênero | contagens idênticas |
| 4 planner em `science-2016` | idêntico (42 frases em 16 textos) |
| 5 padrões novos | o nono conjunto não tem nenhum dos dois: P3 e P4 ficam **conferidos só no desenvolvimento** |
| 6 R9 | idêntico ao congelado: 564/565 em notícias e 632/632 em ciência. Nenhuma linha se perdeu em relação ao congelado; a que falta é um placar trocado, que os dois códigos deixam passar |

Nenhum critério falhou. A conferência mostra que nada piorou em texto novo; ela não prova as duas correções, porque não havia caso delas. Não fiz nenhuma correção depois dela.

## S1: fontes históricas

Li as páginas em 23/12/2026. Acesso público não é licença: sem termo que permita a redistribuição, nenhum texto entra no produto.

| Fonte | O que a página diz | Decisão |
|---|---|---|
| CHLP-HistLing (UFRJ) | site desabilitado "por motivo de segurança"; as páginas do corpus dão 404 | `UNAVAILABLE` |
| LHisPB (UEL) | consulta pública, sem licença nem termos | registrado, licença desconhecida, não usado |
| PHPB e PHPP | arquivos para baixar, com pedido de citação e sem licença | registrado, não usado |
| PHPB Hub | o `robots.txt` permite busca e referência, recusa treino de IA e lista os robôs de IA que não admite | leitura encerrada nesse ponto; nada do Hub é usado |
| Tycho Brahe (Unicamp) | grátis para ensino e pesquisa; "not in the public domain"; sem uso comercial nem redistribuição | `RESTRICTED`; não entra num produto MIT |
| Beaurepaire-Rohan, 1889 | domínio público (o autor morreu em 1894) | usado em A3 e A4 |
| Câmara dos Deputados, discursos | item 29 dos termos: domínio público, com citação da fonte | usado em O1; os textos ficam fora do Git |

## A3 e A4: vocabulário regional de 1889 (`ebb4994`)

O atlas ganhou 109 registros de 19 estados. Cada verbete tem a mesma marca de província em duas digitalizações independentes e foi lido um a um. O projeto redigiu os sentidos.
- **O que o registro afirma:** um lexicógrafo anotou aquela forma, com aquele sentido, naquela província, em 1889. Não afirma frequência, exclusividade nem uso atual. Por isso `share` é nulo.
- **Quando aparece:** só se a pessoa pedir um período igualmente antigo. `regional check` mostra então o registro (`recorded_here`) e o sentido da época. Sem período antigo, a resposta é a mesma de antes, e `suggest` não oferece nenhuma forma nova.
- **Limite:** é uma única obra, de um único autor. Entre 1889 e 1994 o atlas continua sem evidência regional datada.

## O1: oralidade

São cem discursos de plenário por ano, transcritos pela taquigrafia: `speech-2024` para desenvolvimento e `speech-2023` para conferência. É fala formal transcrita. Não representa conversa, e as marcas de hesitação já vêm retiradas.

| Medida | `speech-2024` | `speech-2023` (uma vez) |
|---|---|---|
| sinais em texto publicado | 3: 1 deslize real ("às família") e 2 falsos alarmes | 4: 2 deslizes reais ("as garagem", "os nossos irmão") e 2 falsos alarmes |
| plural injetado | 33/40 | 32/40 |
| "nós" com verbo no singular | 23/40 | 19/40 |
| repetição injetada | 33/40 | 28/40 |
| crase injetada | 3/3 | 11/11 |
| "houveram" | 1/2 | 1/1 |
| subjuntivo | 18/18 | 30/30 |
| planner | 10 frases em 5 textos | 10 frases em 9 textos |

Nenhum padrão chegou a três falsos alarmes no desenvolvimento, então nenhuma regra gramatical mudou, e a conferência só descreve o estrato. Todos os falsos alarmes são sugestões, sem correção automática.

**Um furo de fidelidade.** No R9 da fala, 489 de 490 e 480 de 481 mudanças foram pegas. As duas perdidas eram horas trocadas em "9h38min" e "14h30min": o formato não era lido como dado, e uma reescrita podia mudar a hora sem aviso. A correção (`728dc55`) passa a ler "14h30min", "20h10m" e "2min10s". Nos 26 textos de todos os corpora com esse formato, as mudanças pegas foram de 123 para 125 em 125, sem alarme novo em texto limpo.

Isso foge da letra do adendo, que só previa correção para falsos alarmes. Corrigi porque trocar uma hora em silêncio fere o primeiro gate do projeto. Como a correção veio depois da leitura de `speech-2023`, ela **não está conferida em fala nova**. Fiz uma verificação a mais, fora do plano, em dois textos do nono conjunto que têm o formato: o código congelado deixou passar as quatro trocas de hora que plantei, e o novo pegou as quatro.

## G1 e C1: gêneros e comunidades (`1c5b552`)

- **G1:** o catálogo ganhou `discurso-de-plenario`. O orador fala com vários destinatários no mesmo texto (o presidente da sessão, os colegas, o público), então mudar de tratamento entre eles não é erro. O gênero vale quando a pessoa o informa. Sem isso, o roteador não reconhece 93 dos 100 discursos de 2024.
- **C1:** contei os termos dos packs de comunidade nos corpora datados (`evals/v022/COMMUNITY_COUNTS.json`). Os acadêmicos são raros nos artigos, e os de jogos e tecnologia não aparecem. Nenhum pack subiu de nível e nenhum pack novo entrou (`NOT_ADOPTED`): falta um corpus licenciado dessas comunidades.

## V1: temas e voz autoral

Nenhuma mudança de produto. Saber se a voz de alguém foi preservada depende de leitores humanos, na revisão cega (H1).

## M1 e Q1: manutenção e integração

- **M1:** a política `soturine-upstream-maintenance` v1 está nos sete repositórios, sem contradição entre as cópias. Não precisou de mudança.
- **Q1:** os PRs #20 a #25 estão integrados. #20, #21 e #23 passaram pela CI #146. #24 e #25, que mudaram o `redact.py` depois dela, entram na CI final desta rodada.

## Padrões registrados, sem correção

| Padrão | Exemplo | Por que não entrou |
|---|---|---|
| clítico antes de subjuntivo de desejo | "Deus os abençoe" (um em cada conjunto), "o Senhor as console" | dois casos no desenvolvimento; o terceiro só apareceu na conferência; é sugestão, nunca correção automática |
| passiva com "por muitos" | "um segmento da sociedade que por muitos está esquecido" | um caso, na conferência |
| tratamento misturado com dois destinatários | três discursos de 2023 | a entrada de gênero orienta o agente; o diagnóstico não separa destinatários |
| arroba depois de ponto | menção a usuário colada a um ponto (`ft-0385`) | um caso, anterior à rodada |
| **nome científico depois de parêntese** | "(Coturnix coturnix)" é lido como palavra repetida, com **correção automática** que apagaria metade do nome | achado da conferência, igual nos dois códigos; no meio da frase a regra já preserva o nome. É a pendência mais séria da rodada, porque a ação é automática |
| placar trocado | "1x0" por "8x0" passa sem aviso | achado da conferência (R9), igual nos dois códigos; fere a fidelidade |
| "fazer" com sujeito no plural antes de tempo | "os manifestantes fizeram um minuto de silêncio" é lido como "fazer" impessoal | um caso, na conferência; é sugestão |

## Herdados e limites

| Item | Estado |
|---|---|
| H1 revisão humana cega, H2 holdout independente | BLOCKED (pessoas): sem eles não há 1.0 |
| B4 condensação; B9 Codex e Gemini | BLOCKED (medição; hosts) |
| composto sem hífen com substantivo ("os conta próprias"); P3 do planner com uma pista fraca sozinha (`sci-0048`) | sem mudança |

- A classificação de cada sinal como deslize ou falso alarme é da equipe. Nenhum revisor humano externo a conferiu.
- "nós" com verbo no singular é pego em cerca de metade dos casos injetados na fala.
- Os corpora novos cobrem fala formal e vocabulário de 1889. Conversa espontânea, comunidades digitais e regionalidade do século XX continuam sem fonte licenciada.

# Matriz de promessas: única e cumulativa (v0.37)

Esta matriz continua a da [v0.36](../v0.36/PROMISE_MATRIX.md), a da [v0.35](../v0.35/PROMISE_MATRIX.md), a da [v0.33](../v0.33/PROMISE_MATRIX.md) (a v0.34 não teve versão), a da [v0.29](../v0.29/PROMISE_MATRIX.md) (da v0.30 à v0.32 também não houve), a da [v0.27](../v0.27/PROMISE_MATRIX.md) (a v0.28 também não teve), a da [v0.26](../v0.26/PROMISE_MATRIX.md), a da [v0.25](../v0.25/PROMISE_MATRIX.md) e a da [v0.24](../v0.24/PROMISE_MATRIX.md), a primeira cumulativa, e substitui a leitura das anteriores. Tem **uma linha por ID original** e o estado de hoje. As matrizes anteriores ([v0.14](../v0.14/PROMISE_MATRIX.md) e os deltas da [v0.15](../v0.15/PROMISE_MATRIX.md) à [v0.23](../v0.23/PROMISE_MATRIX.md)) continuam como histórico. Nenhum ID foi apagado nem renomeado, e `evals/test_v024_promise_matrix.py` confere isso, nesta cópia, que é a vigente.

Estados:

| Estado | Quer dizer |
|---|---|
| `PASS` | cumprido, com evidência que se repete |
| `TESTED_LOCAL` | implementado e testado aqui; sem medida externa |
| `MEASURED_SMALL` | medido em amostra pequena; não sustenta afirmação de superioridade |
| `PARTIAL` | parte cumprida; a linha diz o que falta |
| `FRESH_HOLDOUT` | confirmado em texto não lido antes, escolhido pelo próprio projeto; **não** é holdout independente |
| `BLOCKED` | depende de pessoas, decisão, plataforma ou fonte |
| `NOT_RUN` | não executado |
| `NOT_ADOPTED` | medido e recusado |
| `ACCEPTED_RISK` | risco aceito pelo mantenedor |
| `N/A` | não se aplica ou deixou de se aplicar |

## Gates da 1.0

| ID | Promessa | Estado | O que mudou | O que falta |
|---|---|---|---|---|
| G1 | fidelidade separada de naturalidade | PARTIAL | trecho apagado nas pontas (`efa5889`), hexadecimal (`c9f46bb`) e "a partir de" (`665226c`); R9 sem linha perdida; citação não é mais corrigida (`aadc38f`, v0.25), mudança em citação longa é apontada (`29ac552`, v0.26) e citação de sinais misturados é protegida (`d4e36f8`, `56f2996`, v0.27); a que atravessa parágrafos não é corrigida sozinha (`52e7d41`, v0.29), mas o `compare` ainda não a protege | revisão humana cega; holdout independente |
| G2 | consistência de voz | PARTIAL | sem mudança | corpus consentido de autor e avaliação humana |
| G3 | regionalidade | PARTIAL | atlas datado em 1853, 1889, 1898 e 1928 (`f72bfa6`) | revisão por falantes; de 1929 a 1993 sem fonte; DF sem evidência |
| G4 | falsos positivos | PARTIAL | crase: em texto novo, crases certas tiradas 6 → 1 e alarmes falsos 11 → 6 (`a26ea4a`); alertas graves falsos ao corrigir a crase: 373 → 21 em 516 frases (`665226c`); na v0.25, citações alteradas 25 → 0 de 124 em texto novo | holdout independente |
| G5 | proveniência e licença | ACCEPTED_RISK | Q05, opção 1 (21/12/2026); as três fontes novas têm base de domínio público conferida | a primeira estável limpa passa a ser a Latest |
| G6 | regressões bloqueiam a release | PASS | na CI final da rodada | — |
| G7 | detector fora do objetivo | PASS | sem mudança | — |
| G8 | Skill sozinha e em nível de sistema | MEASURED_SMALL | 16 sessões ao vivo, todas com a entrega certa ([AUDIT](../v0.24/AUDIT.md#f7-tarefas-ao-vivo)) | campanha maior, juiz cego, outros hosts |
| G9 | adapter ou modelo especializado | N/A | não adotado; não é requisito da 1.0 | — |

## Requisitos canônicos (VN-L01 a VN-L35 e testes T01 a T35)

Cada família de teste T tem o número do requisito L, como na [rastreabilidade canônica](../../research/LINGUISTIC_INTELLIGENCE_TRACEABILITY.md).

| ID | Teste | Promessa | Estado | Evidência mais recente e o que falta |
|---|---|---|---|---|
| L01 | T01 | reconciliação e baseline | PASS | esta matriz; tags e CI conferidas por SHA |
| L02 | T02 | Skill conduzida pelo agente | PARTIAL | v0.24: aciona em 2 de 4 pedidos de texto e em nenhum dos 2 alheios; descrição ampliada não adotada (F7) |
| L03 | T03 | engine local, sem chave nem rede | PASS | instalação limpa do wheel a cada rodada |
| L04 | T04 | TaskContext aberto | TESTED_LOCAL | gênero explícito (v0.20) e discurso de plenário (v0.22); sem gênero informado, muito texto fica sem classe, de propósito |
| L05 | T05 | ortografia, hífen, pontuação | PARTIAL | conferido em texto novo a cada rodada; falta holdout independente |
| L06 | T06 | concordância, regência, crase | PARTIAL | crase confirmada em texto novo na v0.24 (186 → 203 de 206 erros injetados); plural certo de "fazer" e "haver" (v0.33): em texto novo, com registro formal, 79 de 354 correções o estragavam e agora 1; falta holdout independente |
| L07 | T07 | semântica, coesão, papéis | PARTIAL | F1, F2 e F9 desta rodada; julgamento humano falta |
| L08 | T08 | literatura e escolha autoral | PARTIAL | gênero literário explícito zera edições não pedidas (v0.20); juízo humano falta |
| L09 | T09 | diagnóstico com explicação | PARTIAL | adjetivo em -ar deixa de receber explicação de verbo (`9f4c4f7`) |
| L10 | T10 | NO_CHANGE quando correto | MEASURED_SMALL | 5 de 5 textos bons devolvidos iguais nas sessões da v0.24 |
| L11 | T11 | orçamento de correções | MEASURED_SMALL | correções automáticas que estragavam crase certa: 6 → 1 na primeira conferência, 0 nos textos já lidos depois do ajuste; citação só recebe sugestão (v0.25); "haver" perto de grafia antiga só recebe sugestão (v0.33); palavra repetida só recebe sugestão (v0.35): 2.082 correções automáticas em texto novo passam a nenhuma |
| L12 | T12 | atlas multirregional | TESTED_LOCAL | ALiB (três inquéritos) e quatro vocabulários datados |
| L13 | T13 | polissemia e dialeto | TESTED_LOCAL | o mesmo referente seguido de 1853 a 1928; revisão por falantes falta |
| L14 | T14 | história e ortografia | TESTED_LOCAL | "histórico" não depende mais do relógio (`f72bfa6`) |
| L15 | T15 | oralidade e comunidades | PARTIAL | só fala formal transcrita; conversa e comunidades sem fonte licenciada |
| L16 | T16 | Knowledge Registry e Watcher | PASS | 48 fontes registradas |
| L17 | T17 | governança de corpus privado | PARTIAL | nenhum corpus privado usado, por regra |
| L18 | T18 | ingestão e mapa de origem | PARTIAL | manifesto por conjunto, com hash e licença |
| L19 | T19 | splits e independência | PARTIAL | conjuntos novos por regra commitada antes; ninguém de fora escreveu um |
| L20 | T20 | Voice Profile e Drift | TESTED_LOCAL | capacidade; o rótulo calibrado v3 foi recusado (NOT_ADOPTED na 0.13) |
| L21 | T21 | proteção científica | PARTIAL | cautela reescrita legítima vira pergunta (v0.15) |
| L22 | T22 | citações, fórmulas, estrutura | PASS | citação de qualquer tamanho (v0.26): de 83 citações longas em texto novo, a palavra apagada era apontada em 6 e agora é em 83; sinais misturados (v0.27): de 87 palavras apagadas em citações de sinais misturados, em texto novo, 17 eram apontadas e agora são 87; citação entre parágrafos (v0.29): o PROOFREAD alterava 138 de 178 em texto novo e agora nenhuma, mas o `compare` não a protege |
| L23 | T23 | templates e normas | TESTED_LOCAL | dois templates; normas pagas da ABNT dependem de uma pessoa |
| L24 | T24 | layout e documento | PASS | — |
| L25 | T25 | documento longo | PASS | — |
| L26 | T26 | recibo de proveniência | PASS | — |
| L27 | T27 | comparação com baselines | MEASURED_SMALL | v0.24: com e sem Skill empatam em 6 tarefas; nenhuma superioridade |
| L28 | T28 | juízo humano cego | BLOCKED | pessoas; pacote pronto para envio ([HUMAN_REVIEW](../v0.24/HUMAN_REVIEW.md)) |
| L29 | T29 | detectores isolados | PASS | — |
| L30 | T30 | pesquisa e licenças | PASS | três obras em domínio público; Amadeu Amaral (1920) sem cópia acessível |
| L31 | T31 | Observatory e Context Studio | TESTED_LOCAL | sem mudança de tela |
| L32 | T32 | dogfood recíproco | PASS | v0.14 e leitura na v0.20; nada pedido desde então |
| L33 | T33 | UX e compatibilidade | PARTIAL | Claude Code medido; Codex e Gemini NOT_RUN |
| L34 | T34 | segurança, regressão, desempenho | PASS | redação de segredos corrigida (`c9f46bb`) |
| L35 | T35 | release e documentação | PASS | candidata; a estável depende de H1 e H2 |

## Gates de qualificação (Q01 a Q13)

| ID | Promessa | Estado | Evidência mais recente e o que falta |
|---|---|---|---|
| Q01 | identidade e rastreabilidade | PASS | esta matriz e o teste dela |
| Q02 | preservação semântica | PASS | suíte e R9; citação longa conferida em texto novo na v0.26 e a de sinais misturados na v0.27 |
| Q03 | qualidade editorial comparada | MEASURED_SMALL | ganho sobre o modelo na v0.12; empate nas tarefas da v0.24 |
| Q04 | diagnóstico e falsos alarmes | FRESH_HOLDOUT | segunda conferência da v0.24: 251 textos novos, 10 deslizes reais mantidos, alarmes falsos 11 → 6; v0.25: 314 textos novos, sinais publicados idênticos; v0.35: aviso de "Tem" por "há" só com sinal claro, 165 de 166 falsos sorteados somem e 27 de 37 certos também; v0.36: aviso de "para mim" antes de infinitivo, na segunda conferência, 173 de 176 falsos sorteados somem e 14 de 66 certos também; v0.37: aviso de mudança de tempo verbal, na segunda conferência, 296 de 296 falsos sorteados somem e 5 de 16 certos também |
| Q05 | privacidade e licença | ACCEPTED_RISK | histórico aceito em 21/12/2026; redação reforçada na v0.24 |
| Q06 | ativação e hosts | PARTIAL | Claude Code; falha registrada em pedido só de época ou região |
| Q07 | conhecimento, atlas e voz | PARTIAL | atlas TESTED_LOCAL; piloto humano de voz não executado |
| Q08 | documentos nativos | PASS | — |
| Q09 | isolamento de detectores | PASS | — |
| Q10 | juízo humano independente | BLOCKED | pessoas |
| Q11 | dogfood recíproco | PASS | v0.12 e v0.14 |
| Q12 | suíte, pacote, desempenho | PASS | suíte, wheel e CI final |
| Q13 | decisão honesta de release | PASS | candidata, não estável |

## Pacotes da v0.12 (VN12, E, VO)

| ID | Promessa | Estado | Nota |
|---|---|---|---|
| VN12-01 | reconciliação | PASS | — |
| VN12-02 | qualidade editorial | PARTIAL | sem humano |
| VN12-03 | leitura native-first | PASS | — |
| VN12-04 | DOCX seguro | PASS | — |
| VN12-05 | qualificação e UX | PARTIAL | outros hosts |
| VN12-06 | templates e ciência | TESTED_LOCAL | — |
| VN12-07 | voz autoral | TESTED_LOCAL | qualidade depende de H1 |
| VN12-08 | Observatory | TESTED_LOCAL | — |
| E01 | reconciliar o PR 4 | PASS | — |
| E02 | avaliação semântica independente | PARTIAL | sem juiz cego de outro fornecedor desde a 0.13 |
| E03 | meta-avaliação e mutação | PARTIAL | — |
| E04 | contexto aberto | TESTED_LOCAL | ver L04 |
| E05 | documentos nativos | PASS | — |
| E06 | identidade e ativação | PARTIAL | ver Q06 |
| E07 | metamórfico e diferencial | PASS | R9 em cada mudança do `compare` |
| E08 | durabilidade e custo | PASS | evidência selada |
| E09 | governança de corpus | PARTIAL | — |
| E10 | ecossistema | PASS | — |
| VO-01 | autoridade dos sinais | PARTIAL | — |
| VO-02 | auditoria de testes e dados | PASS | — |
| VO-03 | contexto, voz, regional, templates | TESTED_LOCAL | — |
| VO-04 | Skill e qualidade editorial | MEASURED_SMALL | — |
| VO-05 | privacidade, documentos, integração | PASS | — |

## Lacunas nomeadas

| ID | Promessa | Estado | Nota |
|---|---|---|---|
| V011-GAP-14 | lista ampliada de marcadores | NOT_ADOPTED | por decisão: sem regra lexical nova |
| V011-GAP-26 | entidade derivada em condensação | NOT_ADOPTED | por decisão |
| V011-GAP-34 | bloco de condensação no redator | NOT_ADOPTED | duas tentativas medidas (v0.11, v0.13); só conjunto novo com juízes humanos reabre |
| V011-GAP-36 | substituição no lugar | PASS | corrigida na v0.12 |
| V105-GAP-18 | gênero desconhecido | ACCEPTED_RISK | — |
| V105-GAP-23 | NO_CHANGE no braço sem juiz | PASS | explicada na 0.13 |
| GATE-LOC | portão de privacidade com localização | NOT_ADOPTED | conflita com o portão atual, que não ecoa o valor |
| REPLAY-277 | replay das 277 saídas da v0.11 | N/A | arquivos perdidos; não há o que reexecutar |

## Itens da 0.13 (I-01 a I-22)

| ID | Promessa | Estado | Nota |
|---|---|---|---|
| I-01 | auditoria retroativa da primeira janela | PASS | — |
| I-02 | ordem temporal, conteúdo trocado, papéis | PASS | — |
| I-03 | qualificação do juiz como instrumento | PASS | — |
| I-04 | condensação, A/B | NOT_ADOPTED | ver V011-GAP-34 |
| I-05 | Observatory com três versões | TESTED_LOCAL | — |
| I-06 | templates e texto científico | PARTIAL | normas da ABNT dependem de uma pessoa |
| I-07 | corpus real ampliado | PARTIAL | dois conjuntos novos nesta rodada |
| I-08 | atlas e épocas | TESTED_LOCAL | — |
| I-09 | voz calibrada v3 | NOT_ADOPTED | a capacidade por contexto ficou |
| I-10 | hosts | PARTIAL | — |
| I-11 | campanha com juiz cego | MEASURED_SMALL | sem juiz cego |
| I-12 | dogfood e qualificação final | PASS | — |
| I-13 | CI final, merge, tag e pre-release | PASS | — |
| I-14 | estável 1.0 | BLOCKED | H1 e H2 |
| I-15 | juiz em texto real | MEASURED_SMALL | a omissão alinhada que saiu daqui chega às pontas do texto (`efa5889`) |
| I-16 | uso do `compare` pelo agente | MEASURED_SMALL | — |
| I-17 | hook de parada | NOT_ADOPTED | — |
| I-18 | diagnóstico em erros injetados | PASS | — |
| I-19 | dívidas de leitura ("uma hora e meia", "RS") | PASS | — |
| I-20 | roteador em jornalismo | NOT_ADOPTED | — |
| I-21 | entidade derivada | NOT_ADOPTED | sem conjunto medido, sem regra |
| I-22 | Codex e Gemini | BLOCKED | Codex encerrado pelo mantenedor; Gemini ausente |

## Fila da v0.14 (A a E)

| ID | Promessa | Estado | Nota |
|---|---|---|---|
| A1 | contrato do harness do juiz | TESTED_LOCAL | — |
| A2 | omissão de fala em diálogo longo | TESTED_LOCAL | ampliado pela F1 desta rodada |
| A3 | política de evidência durável | PASS | — |
| A4 | registro de normas: sem fonte não é "não se aplica" | TESTED_LOCAL | — |
| A5 | discrepâncias de documentação | PASS | — |
| A6 | uso do `compare` antes de entregar | MEASURED_SMALL | — |
| A7 | diagnóstico em conjunto novo congelado | FRESH_HOLDOUT | medido desde a v0.15 em conjuntos novos |
| A8 | Q05, exposição no histórico | ACCEPTED_RISK | Q05 |
| B1 | atlas: contrato de atestação | TESTED_LOCAL | — |
| B2 | épocas e filologia | TESTED_LOCAL | — |
| B3 | gêneros abertos | PASS | — |
| B4 | condensação | NOT_ADOPTED | ver V011-GAP-34 |
| B5 | templates e normas | TESTED_LOCAL | — |
| B6 | voz por canal, gênero e época | TESTED_LOCAL | capacidade |
| B7 | conhecimento desconhecido, contraditório ou vencido | TESTED_LOCAL | — |
| B8 | Context Studio | TESTED_LOCAL | — |
| B9 | hosts e instalação limpa | PARTIAL | outros hosts |
| C1 | campanha ao vivo | MEASURED_SMALL | — |
| C2 | pacote de revisão humana | BLOCKED | pessoas; pacote refeito na v0.24 |
| D1 | dogfood | PASS | — |
| E1 | matriz de promessas | PASS | — |
| E2 | qualificação e publicação | PASS | — |

## Pessoas e fontes

| ID | Promessa | Estado | Ação que destrava |
|---|---|---|---|
| H1 | revisão humana cega | BLOCKED | enviar `revisao-cega.html` a duas pessoas de fora |
| H2 | holdout independente | BLOCKED | enviar `pedidos-novos.html` a alguém de fora |
| H3 | conversa, comunidades digitais e regionalidade de 1929 a 1993 | BLOCKED | fonte datada com licença |

# Plano da v0.77: "não sei porque", "a cidade que eu moro", "os mesmo critérios", "pode vim"

Aberta em 28/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O problema

De 89 frases com descuidos do dia a dia que escrevi para esta rodada, o programa se calava em 37. Contei os candidatos nos 580 mil parágrafos que o projeto já conhece. O mais comum é "não sei porque": 875 vezes, e o programa apontava uma em cada quatro.

O `compare` tinha um defeito no mesmo ponto. Quem corrigia "não sei porque a loja fechou" para "não sei por que a loja fechou" recebia reprovação, como se a causa tivesse sumido do texto.

## O que muda

| No texto | Sugestão | Tipo |
|---|---|---|
| Não sei **porque** a loja fechou. | por que | `why_form`, forma nova |
| A loja fechou e ninguém sabe **porque**. | por quê | `why_form`, forma nova |
| Quero entender o **porque**. | porquê | `why_form`, forma nova |
| A cidade **que** eu moro é pequena. | em que | `relative_preposition` |
| Os dados **que** dispomos são antigos. | de que | `relative_preposition` |
| Os **mesmo** critérios valem para todos. | mesmos | `same_plural` |
| Ela pode **vim** amanhã. | vir | `vir_form` |
| A atriz, **cuja** foi premiada, saiu. | que | `whose_alone` |
| **Segue anexo** os documentos. | Seguem anexos | `sent_plural` |
| A votação terminou **a** muito tempo. | há | `ha_time`, forma nova |

O `compare` passa a ler "não sei porque" como pergunta, e não como causa. Causa que some de verdade continua reprovando.

O programa se cala onde a frase pode estar certa:

- "eu sei porque vi", "não posso explicar porque é segredo": é causa;
- "as famílias que precisam", "o concurso que participou": quem precisa ou participa pode ser o nome de antes;
- "foi nesta casa que ela nasceu", "é dessa atitude que precisamos": a preposição já veio;
- "tenho a impressão que ele precisa": o "que" não retoma o nome;
- "a realidade que eu vivi": vive-se uma realidade.

Nas 2.402 páginas inteiras já conhecidas, que alguém revisou antes de publicar, as regras deram 10 avisos novos. Todos apontavam para um descuido, menos dois, "a realidade que eu vivi" e "os tempos que eles viveram", que agora ficam calados.

## Conferência

`scripts/experiments/v077_govern.py collect --split conf` colhe parágrafos em um terço das páginas (número divisível por três) de seis arquivos de artigos e dos dois de conversa da Wikipédia de 01/12/2026. As próprias regras escolhem os parágrafos, mais um em cada 300 ao acaso. Fica de fora toda página de que alguma rodada guardou trecho, da v0.50 à v0.76.

Leio até **50** achados de cada tipo e fonte, um por página, e só o que a v0.76 não dizia.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`). Caso duvidoso conta como errado.
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos, e a página das regras diz que a medida é pequena. Tipo sem nenhum achado: sai.
3. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação, em pelo menos 1.000 formas (`--split forms`, que ninguém lê, somado às conferências se faltar).
4. Achado da v0.76 que some sem outro no lugar: **zero**.
5. Tempo do `diagnose` e do `compare`: no máximo **5%** a mais que na v0.76, na mediana de seis medidas, três em cada ordem.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

## Resultado da primeira conferência: seis tipos passaram, um falhou

364 parágrafos novos. A coleta foi pequena porque quase todas as páginas em que as regras acham algo já tinham dado trecho a uma rodada anterior. Li os 233 achados que a v0.76 não dizia.

| Tipo | Errados | |
|---|---|---|
| "não sei porque" | 2 de 86 | 2% |
| "a cidade que eu moro" | 3 de 61 | 5% |
| "os mesmo critérios" | 2 de 49 | 4% |
| "segue abaixo alguns exemplos" | 0 de 7 | menos de dez, todos certos |
| "a pouco tempo" | 0 de 5 | menos de dez, todos certos |
| "pode vim" | 0 de 2 | menos de dez, todos certos |
| **"a atriz, cuja foi premiada"** | **5 de 23** | **22%: falhou** |

"Cuja" caía em "o dito cujo", no Hotel Cujas, num título e em "cuja não aceitação". Agora o programa só fala quando depois de "cujo" vem mesmo um verbo. Corrigi também as causas dos sete erros dos outros tipos: "Se Não Sabe Porque É Que Pergunta" (título), "não sei porque mas" ("por quê"), "os prédios que o circundam pertencem", "os fatos que a lei dispõe", "os bens que precisamos nos esforçar para salvar", "essas mesmo pequenas" e "as mesmo foram" ("mesmas").

A segunda tentativa usa páginas novas (`--split second`), com os mesmos critérios. Leio de novo todos os tipos.

## Resultado da segunda conferência: passou

391 parágrafos de outras páginas. Li os 250 achados que a v0.76 não dizia. Caso duvidoso conta como errado.

| Tipo | Errados | |
|---|---|---|
| "não sei porque" | 6 de 95 | 6% |
| "a cidade que eu moro" | 3 de 71 | 4% |
| "a atriz, cuja foi premiada" | 1 de 29 | 3% |
| "os mesmo critérios" | 0 de 43 | 0% |
| "a pouco tempo" | 0 de 5 | nas duas conferências, 0 de 10 |
| "segue abaixo alguns exemplos" | 0 de 4 | nas duas, 0 de 11 |
| "pode vim" | 0 de 3 | nas duas, 0 de 5 |

Os erros de "não sei porque" vinham de causas de verdade ("ninguém sabe porque nunca contamos", "são fáceis de entender porque…") e do acento oferecido antes de um aparte ("isso explica porque, segundo ela, …" pede "por que"). O programa agora trata esses casos. As correções só calam ou trocam a forma nesses casos, e por isso não houve terceira leitura.

## Qualificação

| critério | limite | resultado |
|---|---|---|
| 1. achados errados, por tipo | 10% | "não sei porque" 6%, "a cidade que eu moro" 4%, "cuja foi premiada" 3%, "os mesmo critérios" 0% |
| 2. tipo com menos de dez achados | todos certos | "segue abaixo" 11 de 11, "a pouco tempo" 10 de 10, "pode vim" 5 de 5, nas duas conferências |
| 3. forma oferecida que faz o `compare` reprovar, fora de citação | zero | zero, em 1.112 |
| 4. achado da v0.76 que some sem outro no lugar | zero | zero |
| 5. tempo do `diagnose` e do `compare` | +5% | `diagnose` 3,1% a mais, `compare` 1,3% a mais |
| 6. suíte inteira; nada corrigido sozinho | — | passa |

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Wikipédia não é redação de escola nem e-mail de trabalho.

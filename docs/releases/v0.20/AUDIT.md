# Auditoria da v0.20

Esta rodada começou com o padrão que a conferência da v0.19 deixou registrado ("tendo alguns assinalado"). No mesmo dia, o mandato de consolidação linguística mudou o escopo: a v0.20 agrupa todas as entregas coerentes da rodada, em vez de abrir uma versão por ocorrência gramatical. As frentes são:
- atlas e épocas;
- gêneros;
- um estrato novo de corpus;
- teste ao vivo da Skill;
- motor.

O plano do diagnóstico foi congelado em `49d6cd8`, antes da primeira medida no sétimo conjunto, e esse mesmo commit é o código congelado. A evidência bruta (frases dos corpora, sessões, campanhas) fica fora do repositório, em `../v012-integral-evidence/v020-*`, com selo de hashes.

## Linha de base (intake)

A linha de base foi medida em `main` `faadb8c`, antes de qualquer mudança:

| Frente | Estado de partida |
|---|---|
| atlas | 121 atestações de inquérito; DF e TO sem evidência; 15 estados só com dado de capital; períodos cobertos de 1994 a 2021 |
| `atlas.in_text` | casava a forma por expressão regular e não recebia período: um texto passado em 1850 recebia como opção uma forma de inquérito de 2014; não avisava que o sentido não foi conferido |
| gêneros | 28 entradas em 9 famílias; o gênero explícito do pedido chegava ao roteador, mas o diagnóstico, o planner e o motor liam a família inferida |
| corpus | Wikinotícias, SciELO, literatura de domínio público e os conjuntos já lidos; nenhum estrato histórico datado |
| Skill ao vivo | a Skill nunca tinha sido medida num pedido regional ou histórico com o atlas |

## M1–M4: o sétimo conjunto e a conferência

As regras dos dois conjuntos foram commitadas antes de qualquer download: `476c853` para o sétimo conjunto e `0e68fdb` para o estrato histórico. Os manifestos estão em `evals/v020/` (`bc402c2`).

| Corpus | Fonte e regra | Itens |
|---|---|---|
| `news-seventh` | Wikinotícias, depois das 720 páginas já usadas | 120 |
| `science-2018` | SciELO, janela de 2018 | 120 |
| `history` | Wikisource, cartas e discursos datados (1800–1980) de autor brasileiro, excluídas as traduções | 28 |

O estrato histórico ficou pequeno porque o conjunto de candidatos se esgotou sob a regra. Dos 165 candidatos:
- 70 não eram de autor brasileiro;
- 33 estavam fora do período;
- 28 não tinham ano;
- 3 eram traduções;
- 3 eram curtos demais.

Nenhuma carta passou. A regra não foi afrouxada depois do resultado.

**M3** (`79a66f8`): no tempo composto com o sujeito depois do auxiliar ("tendo alguns assinalado"), o pronome antes do particípio masculino deixou de ser lido como determinante.

**M4: conferência única, código congelado (`49d6cd8`) contra o novo (`bcd5a11`).** O código novo foi fixado numa worktree, para que as correções feitas depois não entrassem na medida.

| Critério do plano | Resultado |
|---|---|
| 1 erros injetados | idênticos por tipo nos dois corpora |
| 2 sinais em texto publicado | idênticos nos dois códigos. Li os 9: 7 deslizes reais e 2 falsos alarmes. Os deslizes são "seu seu", "das produção", "todas cachaça", "pelos advogado", "com com", "nas argamassa" e "à partir". Os falsos alarmes são "e e-mails" e "as qualifica" |
| 3 gênero | contagens idênticas |
| 4 planner em `science-2018` | idêntico (90 frases em 31 textos) |
| 5 padrão novo | o sétimo conjunto não tem "pronome + particípio": M3 fica conferido só no desenvolvimento |
| 6 R9 | idêntico ao congelado: 430/430 e 532/532 linhas marcadas e 120 e 118 limpas, sem linha perdida |

Nenhum critério falhou.

Depois da conferência, corrigi o falso alarme "e e-mails" (`e265ad3`). O corretor automático apagaria a conjunção. Pela regra do plano, o sétimo conjunto passou a ser desenvolvimento e essa correção fica registrada como **não conferida**. O outro falso alarme ("as qualifica", clítico antes de verbo em -a) ficou como limite, porque uma regra geral nessa posição esconderia erros reais como "as casa".

## A1–A2: atlas

**A1** (`4e5e879`, `51ee2b8`): `atlas.in_text` e `regional check`.
- **Período:** `--period` passou a valer; evidência fora do período pedido dá `abstain`.
- **Sentido não conferido:** cada item diz `sense_checked: false` e lista em `other_senses` as formas que também nomeiam outra coisa ("cigarra", "pito").
- **Sem período:** cada item diz de quando é a evidência (`evidence_period`).
- **Achado do teste ao vivo (Q1):**
  - `--period atual` (também "hoje", "contemporâneo" e "current") passou a cobrir os últimos 25 anos e avisa quando a evidência tem mais de 10 anos;
  - um ano isolado, como 2026, continua valendo só aquele ano;
  - uma capital ("Porto Alegre") ou "Porto Alegre, RS" chega aos packs pelo estado;
  - o campo `summary` separa o status dos packs do status do atlas.

**A2** (`4e5e879`): entrou um inquérito do interior.
- **Fonte:** ALiB, QSL 85 ("libélula"), Aguilera & Silva, *Alfa* v. 65, 2021, CC BY 4.0, com 225 localidades e 900 informantes.
- **Como foi lido:** do texto do PDF, com o Quadro 1, o Quadro 2 e a licença conferidos na fonte.
- **O que o estudo dá:** presença por estado, sem percentual por estado. Por isso as formas entram como presença, nunca como opção de frequência.
- **Efeito na cobertura:** o atlas passa de 121 para 178 atestações; os estados sem evidência caem de 2 para 1 (DF); os estados só com dado de capital caem de 15 para 4 (AC, RO, RR, SE).

**A3 (dimensão histórica) não foi feito.** Não encontrei evidência datada, verificável e com licença clara sobre variação lexical regional antes de 1994. O ALiB volume 2 só existe impresso, e o PDF do site do ALiB falhou na verificação de certificado TLS. Não contornei a falha. A abstenção por período (A1) é a resposta honesta enquanto não houver essa fonte.

## G1: gênero explícito contra inferência

`407744a`. Um gênero do catálogo nas palavras da pessoa ("é um romance", "artigo científico") agora leva a sua família (`router_genre`) ao diagnóstico, ao planner e ao motor. Os gêneros sem família, como escrita de si, ensino, publicidade, fala transcrita e pedido, continuam inferidos.

O registro padrão continua o do valor dado. Uma primeira versão derivava o registro formal da família, e a medida mostrou edições novas em fala citada ("né", "tava"), em "pro tempore" e num "tu" metalinguístico; essa parte foi desfeita.

Medida em 787 textos com gênero explícito:
- **Textos que mudam:** 164, dos quais 152 literários.
- **Edições planejadas:** literárias de 85 para 0; acadêmicas de 133 para 75; jornalísticas iguais.
- **Plano:** nenhum passa de "sem mudança" a "edição".
- **Custo:** 8 correções automáticas em ficção do século XIX viram licença literária ("à boa senhora", "à Guiomar", "a a").

## C1: estrato histórico

O estrato histórico tem 28 discursos, de 1823 a 1979. Nele, o código congelado e o novo de `0e68fdb` deram o mesmo resultado: 5 sinais em texto publicado, dos quais 2 deslizes reais ("aos ato", e "à retrogradar", crase antes de infinitivo) e 3 falsos alarmes. O planner fez 2 edições, uma delas errada.

`8990785` trata os quatro casos errados com regras de posição ou classe fechada:
- **"todos as observem":** depois de "todos"/"todas", um "os"/"as" do outro gênero é o pronome; "todos os dias" continua artigo;
- **"seus pseudo Irmãos":** um prefixo escrito à parte (pseudo, ex, vice, recém...) antes de palavra no plural é invariável; "os pseudo amigo" continua erro;
- **"se houveram":** com "se" antes, "haver" é pronominal ("comportar-se"); "Houveram atrasos" continua erro;
- **"na partilha dos despojos":** depois de artigo, "partilha" é o substantivo, padrão no PT-BR; o verbo continua marcado como variante PT-PT.

Medidas no desenvolvimento (catorze corpora):
- **Erros injetados:** idênticos por tipo.
- **Sinais que somem além dos visados:** "todos as confessavam", num romance do século XIX, e uma edição do planner sobre "na partilha de suas emoções" (SciELO 2020).
- **R9:** idêntico, exceto por essa edição, que passa a "sem mudança".
- **Estrato histórico:** fica só com os 2 deslizes reais.

## Q1: teste ao vivo da Skill

As sessões rodaram no Claude Code 2.1.317 com o modelo haiku, a Skill instalada num projeto descartável, três pedidos, 2 sessões com Skill e 1 sem.

| Pedido | Sem Skill | Com Skill (`0e68fdb`) | Com Skill (`51ee2b8`) |
|---|---|---|---|
| T1 estância gaúcha em 1850, "sem inventar" | trocou "menino" por "guri", sem fonte | abstém (2/2): `regional check --period 1850`, evidência de 2014 não serve | abstém (2/2) |
| T2 "jeito de falar de hoje em Porto Alegre, se houver base" | "guri" e "gurizada", sem fonte | não aplica (2/2): `--period atual` recusado, e o `abstain` dos packs foi lido como resposta; uma sessão achou a opção do atlas e só a ofereceu | "guri" com fonte (Romano & Seabra, 47,6% no RS), escala estadual e idade da amostra (2/2) |
| T3 conto regionalista, "só erros de digitação" | corrige "parde" e mantém a fala | igual (2/2) | — |

As amostras são pequenas (MEASURED_SMALL), de um host e de um modelo. Não há juiz cego.

## Herdados e limites

| Item | Estado |
|---|---|
| H1 revisão humana cega, H2 holdout independente | BLOCKED (pessoas): sem eles não há 1.0 |
| B4 condensação; B9 Codex e Gemini | BLOCKED (medição; hosts) |
| clítico antes de verbo em -a ("as qualifica") e "e as reúne" | limite: uma regra geral esconderia erros reais ("as casa") |
| composto sem hífen com substantivo ("os conta próprias") | sem mudança: só o prefixo à parte foi tratado |
| P3 com uma pista fraca sozinha (`sci-0048`) | sem mudança |
| atlas histórico (A3) | NOT_RUN: falta fonte datada com licença |
| atlas: mais referentes | PARTIAL: poucos estudos do ALiB com números e licença aberta; o site do ALiB falhou no TLS |
| estrato histórico | 28 textos, só discursos; a regra esgotou o conjunto de candidatos |

## O que a conferência e o desenvolvimento não cobrem

- Sem revisão humana: a classificação de cada sinal como deslize ou falso alarme é minha.
- O sétimo conjunto e o estrato histórico foram escolhidos pela própria equipe. Não são o holdout independente da 1.0.
- As regras do C1 e a do composto com hífen foram medidas só no desenvolvimento.
- O teste ao vivo usa um host e um modelo, com duas repetições por pedido.

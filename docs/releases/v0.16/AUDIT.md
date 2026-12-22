# Auditoria da v0.16

Rodada de precisão do diagnóstico e do planner. O plano foi congelado em `bbf12ba`, antes da primeira medida no terceiro conjunto de conferência. O mesmo commit é o código congelado. Toda a evidência bruta (frases dos corpora, rótulos, campanhas) fica fora do repositório, em `../v012-integral-evidence/v016-*`.

## G1 — terceiro conjunto de conferência

A regra foi commitada em `d6241d6`, antes de qualquer texto ser baixado. Os manifestos estão em `0d570dd`.

| Corpus | Fonte e regra | Itens | Sobreposição com conjuntos anteriores |
|---|---|---|---|
| `news-third` | Wikinotícias, `Categoria:Brasil`, semente 7, depois das 240 páginas da 0.13 e da 0.15 | 120 | 0 páginas |
| `science-2022` | SciELO, janela de 2022, semente 11 | 120 | 0 pids, 0 DOIs |

É um holdout novo, mas escolhido pela própria equipe. Não é o holdout independente da 1.0.

## G3 — diagnóstico

O que vem depois de um determinante plural passa a ser lido por classe de palavra e por grafia, nunca por lista de substantivos:
- preposição: "impactos diversos sobre", "os até";
- grafia estrangeira (k, w, y, "th"): "as fake news", "dos think tanks";
- plural latino: "os loci";
- símbolo maiúsculo antes da mesma palavra: "Al/Na na".

Uma palavra com acento escrito antes do ditongo final ("família", "prévia") é nome, não o imperfeito. Com isso, "que as prévia" passa a ser sinalizado.

**Desenvolvimento** (seis corpora já lidos, código congelado contra o novo):
- nenhum tipo de erro injetado caiu;
- plural nas notícias: de 35 para 36 de 40;
- plural nas notícias novas da v0.15: de 29 para 32 de 40;
- 10 falsos alarmes da conferência da v0.15 sumiram;
- um deslize real passou a ser pego: "a liminar que proibía as prévia do PMDB".

## G4 — gênero acadêmico

Na v0.15, o roteador classificou como `unknown` 73 das 120 discussões científicas, e esses textos perdiam as isenções do gênero acadêmico. As citações existiam, mas em formas que as pistas não liam:
- com espaços dentro dos parênteses: `( Autor, 1999 )`, como vem o texto do SciELO;
- com vários autores (ABNT ou APA), com página ou com "cf.";
- narrativas: `Segundo Autor (2019)`, `Autor (2019) mostra`.

| Corpus | `academic` antes | `academic` depois |
|---|---|---|
| science (2024) | 40 | 62 |
| science-2023 | 38 | 59 |
| news, news-fresh, literary | 2, 0, 0 | 2, 0, 0 |
| fire-trial | 4 | **5** |

**Desvio da regra congelada.** O plano dizia "nenhum `academic` novo em `fire-trial`". O novo é o ft-0062, um resumo acadêmico de linguística que o próprio corpus rotula assim, com a citação `(HALLIDAY; MCINTOSH ; STREVENS, 1964;`. A inferência está certa, mas a regra, como foi escrita, não foi cumprida. Fica registrado em vez de reescrever o plano.

## G5 — motivos do planner

- Uma abreviação de chat toda em maiúsculas é sigla ("TB", tuberculose).
- Um estrangeirismo antes de parêntese ou depois de operador é função de fórmula ("log(peso)", "y = log x").
- Um termo com inicial maiúscula dentro de uma sequência de palavras maiúsculas é parte de nome ("Interferon-Gamma Release Assay").
- Uma versão depois do termo ("release 2.4") continua contando: a primeira versão da regra a escondia, e a suíte barrou.

**Planner nas discussões de 2024**, com os rótulos da v0.15:
- as frases propostas foram de 136 para 115;
- das 22 que saíram, 16 eram ruins, 6 discutíveis e nenhuma justificada;
- entrou 1 frase, a fala transcrita de um participante, sem aspas (`meaning_risk`). Ela só passou a ser proposta porque o texto agora é acadêmico;
- `unjustified` + `meaning_risk` foi de 52/136 (38%) para 37/115 (32%).

## Qualificação no desenvolvimento

- Suíte completa: 1788 passaram e 3 foram pulados.
  - Rodada com `PYTHONUTF8=1`.
  - Com `-X utf8`, um teste antigo (`test_rewrite_with_a_model_command_and_set`) falha também no código congelado: o processo filho que imita o modelo não herda o modo UTF-8. A falha é do ambiente, não da mudança.
- Campanha offline (R9) idêntica à final da v0.15 nos seis corpora: 1629/1632, 557/557, 595/598, 644/644, 566/566 e 626/626. Só mudam decisões do planner nas discussões científicas (`edit` → `no_change`: 6 e 9; `no_change` → `edit`: 1).

- Instalação da wheel num venv novo: versão `0.16.0rc1`; as três mudanças funcionam (citação com espaços → `academic`; "que as prévia" sinalizado e "as fake news" não; "TB" não é chat); `doctor` OK. A suíte foi repetida depois da troca de versão: 1788.

## G6 — conferência única (código congelado `bbf12ba` contra o novo `0d570dd`)

| Critério | Congelado | Novo | Resultado |
|---|---|---|---|
| 1. Erros injetados: nenhum tipo cai | notícias: tudo igual; ciência: plural 32/40 | ciência: plural **34/40**; o resto igual | passa |
| 2. Sinais em texto publicado: nenhum deslize real perdido, falsos alarmes não aumentam | 4 reais, 7 falsos | 4 reais, 6 falsos | passa |
| 3. Gênero | science-2022: 36 `academic`; news-third: 2 | 53; 2 (nenhum novo) | passa |
| 4. Planner em science-2022: fração `unjustified` + `meaning_risk` menor | 46/127 (36,2%) | 35/104 (33,7%) | passa; nenhuma frase `justified` perdida (3 e 3) |
| 5. R9 nos dois corpora novos, sem linha perdida | — | news-third 578/578; science-2022 633/633 | passa |

**Sinais em texto publicado**, lidos um a um:
- reais:
  - "Fazem 12 anos" e "valor de de R$" nas notícias;
  - "noções das série ABNT" e "aos pronto atendimentos" (pela norma, "prontos-atendimentos") na ciência;
- falsos alarmes:
  - "dos serial killers": inglês sem k, w ou y;
  - "um homem armado os instruía" e "que os oprime e os explora": clítico + verbo, o limite já registrado;
  - "as eSF" e "das eSF": sigla com caixa mista;
  - "das fake news": só no código congelado.

Pela regra congelada, os padrões novos ficam registrados sem correção.

**Planner.** A cadeia nominal continua sendo o motivo que mais erra (17 de 22 propostas `unjustified`). Ela aparece em textos que seguem `unknown` porque não têm nenhuma citação reconhecível: é a abstenção do roteador, não uma falha da pista. A leitura das 128 frases foi feita por modelo, não por pessoa: é descritiva e não sustenta afirmação de qualidade. Rótulos em `../v012-integral-evidence/v016-conf-f3/f3-science-2022.jsonl`.

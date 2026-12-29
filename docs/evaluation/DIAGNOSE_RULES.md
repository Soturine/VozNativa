# Regras do `diagnose`: inventário

> **Estado: vigente (desde a v0.39).** A coluna de ação é conferida por teste (`evals/test_v039_rule_inventory.py`): se o código mudar, o teste falha até esta página mudar.

O que cada regra faz, em que condição, e o que já se mediu dela. **Todas as medidas são do próprio projeto**, lidas pelo agente que escreveu as regras; nenhuma é revisão humana nem holdout independente.

## O que cada ação quer dizer

| Ação | Quem muda o texto |
|---|---|
| `auto_fix` | o PROOFREAD (e os modos que o incluem) aplica sozinho |
| `suggest` | ninguém; o aviso aparece e uma pessoa ou o agente decide |
| `preserve` | ninguém; o achado explica por que a forma fica |
| — | a regra não dá aviso |

**Cinco regras são notas:** `plural_agreement`, `number_clash` e `repeated_sentence`, desde a v0.71, e `missing_accent` e `repeated_word`, desde a v0.76. Elas aparecem na tabela como `suggest`, mas só apontam o lugar: não oferecem forma, têm gravidade `info` e não pedem edição. A nota de acento ainda diz, na mensagem, como a palavra se escreve.

Sete regras corrigem sozinhas em registro formal; cinco delas, também quando o registro é desconhecido; em registro informal, só `daqui_ha`, que é grafia. Três travas valem para todas:

- **dentro de citação**, `auto_fix` vira `suggest`, inclusive na que atravessa parágrafos;
- **encostada numa palavra repetida** ("à à partir"), também;
- **em texto literário**, vira `preserve`.

## Formas da língua

"Desconhecido" é o registro quando nem o pedido nem o gênero o mostram; é o caso mais comum.

| Regra | Exemplo | Desconhecido | Formal | Informal | Literário |
|---|---|---|---|---|---|
| `crase` | A loja abre à partir das nove. | auto_fix | auto_fix | suggest | preserve |
| `infinitive_accent` | É preciso compra-la antes da feira. | suggest | suggest | suggest | preserve |
| `devido_a` | A feira fechou devido as chuvas da semana. | auto_fix | auto_fix | suggest | preserve |
| `daqui_ha` | A obra termina daqui há dois meses. | auto_fix | auto_fix | auto_fix | preserve |
| `nonstandard_subjunctive` | Espero que ele seje avisado hoje. | auto_fix | auto_fix | suggest | preserve |
| `menas` | Havia menas gente na fila. | auto_fix | auto_fix | suggest | preserve |
| `existential_haver` | Haviam muitas pessoas na fila. | suggest | auto_fix | suggest | preserve |
| `impersonal_fazer` | Fazem dois anos que a loja abriu. | suggest | auto_fix | suggest | preserve |
| `plural_agreement` | Chegaram os livro da biblioteca. | suggest | suggest | suggest | preserve |
| `ha_time` | Ela se mudou para a vila a dois anos atrás. | suggest | suggest | suggest | preserve |
| `verb_agreement` | Na vila existe muitos ateliês. | suggest | suggest | suggest | preserve |
| `ainda_assim` | A ponte fechou e ainda sim o ônibus passou por ali. | suggest | suggest | suggest | preserve |
| `lost_crase` | Graças as doações, a escola reabriu. | suggest | suggest | suggest | preserve |
| `plural_accent` | Muitos produtores tem pouca terra. | suggest | suggest | suggest | preserve |
| `number_clash` | A feira parou pelo atrasos na estrada. | suggest | suggest | suggest | preserve |
| `passive_agreement` | Na planta, destaca-se as escolas do centro. | suggest | suggest | suggest | preserve |
| `participle_gender` | Ontem foi realizado a contagem dos votos. | suggest | suggest | suggest | preserve |
| `double_preposition` | Os moradores de das duas ruas votaram. | suggest | suggest | suggest | preserve |
| `esta_estar` | A ponte esta sendo pintada. | suggest | suggest | suggest | preserve |
| `mais_mas` | O jogo foi bom, mais ele não gostou. | suggest | suggest | suggest | preserve |
| `e_is` | Isso não e verdade. | suggest | suggest | suggest | preserve |
| `a_ver` | A chuva não tem nada haver com o atraso. | suggest | suggest | suggest | preserve |
| `tras_traz` | O livro trás uma receita antiga. | suggest | suggest | suggest | preserve |
| `fixed_expression` | A loja abriu mais cedo afim de vender mais. | suggest | suggest | suggest | preserve |
| `future_subjunctive` | Se ele propor outra data, aceito. | suggest | suggest | suggest | preserve |
| `short_participle` | O trem tinha chego cedo. | suggest | suggest | suggest | preserve |
| `needed_agreement` | É necessário a presença do síndico. | suggest | suggest | suggest | preserve |
| `impersonal_se` | Tratam-se de casos raros. | suggest | suggest | suggest | preserve |
| `cujo_article` | Li o livro cujo o autor é padeiro. | suggest | suggest | suggest | preserve |
| `entre_mim` | A briga entre eu e o vizinho acabou. | suggest | suggest | suggest | preserve |
| `ago_twice` | Eles saíram há dois dias atrás. | suggest | suggest | suggest | preserve |
| `word_division` | Não sei oque dizer. | suggest | suggest | suggest | preserve |
| `word_form` | Os degrais da escada quebraram. | suggest | suggest | suggest | preserve |
| `singular_accent` | A caixa contêm pregos. | suggest | suggest | suggest | preserve |
| `hour_crase` | A loja abre das 8h as 18h. | suggest | suggest | suggest | preserve |
| `male_crase` | Ele escreveu à respeito da ponte. | suggest | suggest | suggest | preserve |
| `why_form` | Você saiu porque? | suggest | suggest | suggest | preserve |
| `onde_aonde` | Não sei aonde está a chave. | suggest | suggest | suggest | preserve |
| `verb_government` | Vamos assistir o jogo na praça. | suggest | suggest | suggest | preserve |
| `look_alike` | O juiz assinou o mandato de prisão. | suggest | suggest | suggest | preserve |
| `participle_number` | As caixas foram vendido ontem. | suggest | suggest | suggest | preserve |
| `near_word` | Falta bom censo nessa reforma. | suggest | suggest | suggest | preserve |
| `connective` | A medida que o rio sobe, a ponte some. | suggest | suggest | suggest | preserve |
| `haver_modal` | Devem haver outros caminhos. | suggest | suggest | suggest | preserve |
| `verb_first` | Falta dois parafusos na mesa. | suggest | suggest | suggest | preserve |
| `number_noun` | Comprei dois pão na esquina. | suggest | suggest | suggest | preserve |
| `pronoun_case` | O bilhete veio para eu. | suggest | suggest | suggest | preserve |
| `hour_verb` | Já é duas horas da tarde. | suggest | suggest | suggest | preserve |
| `missing_accent` | A policia fechou a rua. | suggest | suggest | suggest | preserve |
| `misspelling` | Foi uma excessão à regra. | suggest | suggest | suggest | preserve |
| `written_apart` | A feira abre na segunda feira. | suggest | suggest | suggest | preserve |
| `old_hyphen` | A auto-estima dele melhorou. | suggest | suggest | suggest | preserve |
| `old_accent` | A idéia era boa. | suggest | suggest | suggest | preserve |
| `article_gender` | Falta um resposta dele. | suggest | suggest | suggest | preserve |
| `typo` | O tranporte atrasou. | suggest | suggest | suggest | preserve |
| `lost_r` | Vou te ajuda amanhã. | suggest | suggest | suggest | preserve |
| `comma_after_joint` | Gosto do bairro mas, não moro lá. | suggest | suggest | suggest | preserve |
| `which_number` | Os livros do qual falei sumiram. | suggest | suggest | suggest | preserve |
| `accent_in_context` | No inicio foi difícil. | suggest | suggest | suggest | preserve |
| `clitic_hyphen` | Trata se de um erro comum. | suggest | suggest | suggest | preserve |
| `pronoun_place` | Não encontrei-o na padaria. | suggest | suggest | suggest | preserve |
| `verb_form` | Os vizinhos proporam outra data. | suggest | suggest | suggest | preserve |
| `subject_verb` | Eles quer sair cedo. | suggest | suggest | suggest | preserve |
| `time_where` | Houve casos onde a regra falhou. | suggest | suggest | suggest | preserve |
| `it_was_me` | Não foi eu que abri a porta. | suggest | suggest | suggest | preserve |
| `missing_de` | Escolha os livros que você gosta. | suggest | suggest | suggest | preserve |
| `half_adverb` | A sala ficou meia escura. | suggest | suggest | suggest | preserve |
| `singular_crase` | Quanto a história do Brasil, falta muito. | suggest | suggest | suggest | preserve |
| `distance_a` | A vila fica há 20 km da capital. | suggest | suggest | suggest | preserve |
| `tampouco` | Ele não veio, e tão pouco avisou. | suggest | suggest | suggest | preserve |
| `long_participle` | O prêmio foi entregado ontem. | suggest | suggest | suggest | preserve |
| `owner_number` | Li sua mensagens ontem. | suggest | suggest | suggest | preserve |
| `bastante_plural` | Vieram bastante pessoas. | suggest | suggest | suggest | preserve |
| `thousand_gender` | As milhares de cartas chegaram. | suggest | suggest | suggest | preserve |
| `subjunctive` | Embora ele é novo, sabe muito. | suggest | suggest | suggest | preserve |
| `relative_preposition` | A cidade que eu moro é pequena. | suggest | suggest | suggest | preserve |
| `vir_form` | Ele pode vim amanhã. | suggest | suggest | suggest | preserve |
| `same_plural` | Os mesmo critérios valem para todos. | suggest | suggest | suggest | preserve |
| `whose_alone` | A atriz, cuja foi premiada, saiu cedo. | suggest | suggest | suggest | preserve |
| `sent_plural` | Segue anexo os documentos. | suggest | suggest | suggest | preserve |
| `self_agreement` | Ela mesmo fez o bolo. | suggest | suggest | suggest | preserve |
| `pleonasm` | Ele subiu para cima e dormiu. | suggest | suggest | suggest | preserve |
| `subject_comma` | O dono da padaria, chegou cedo. | suggest | suggest | suggest | preserve |
| `nos_agreement` | No fim, nós vai para casa. | suggest | suggest | suggest | preserve |
| `a_gente_plural` | Hoje a gente vamos ao mercado. | suggest | suggest | suggest | preserve |
| `para_mim_infinitive` | Ela trouxe o relatório para mim ler. | suggest | suggest | preserve | — |
| `ter_existential` | Tem muita gente na fila. | suggest | suggest | preserve | — |
| `repeated_word` | O gerente abriu a a porta. | suggest | suggest | suggest | — |

A palavra repetida em texto literário não some: aparece como `repetition`, com `preserve`.

## Coerência do texto

| Regra | Exemplo | Desconhecido | Formal | Informal | Literário |
|---|---|---|---|---|---|
| `repeated_sentence` | O gerente abriu a porta da loja antes da chuva. Choveu. O gerente abriu a porta da loja antes da chuva. | suggest | suggest | suggest | preserve |
| `weekday_date_mismatch` | A reunião será na segunda-feira, 25/12/2026. | suggest | suggest | suggest | suggest |
| `acronym_redefined` | O Conselho Regional de Medicina (CRM) respondeu. Depois, o Cadastro de Registro de Marcas (CRM) mudou. | suggest | suggest | suggest | suggest |
| `tense_switch` | Em 1920 ele fundou o jornal e contratou dois redatores. Em 1922 vende a empresa e viaja para Lisboa. Depois voltou e abriu uma livraria. | suggest | suggest | suggest | — |
| `historical_spelling` | A pharmacia do theatro annunciou hontem que elle offerece um bello chapéo. | preserve | preserve | preserve | preserve |

Com fontes informadas (`--facts`), há ainda `<tipo>_differs` (o valor discorda da fonte, `suggest`) e `<tipo>_not_in_sources` (a fonte não fala dele; é informação, não erro).

## O que se mediu

**Acerto** é a parte dos avisos que estava certa em texto publicado. **Alcance** é quanto a regra acha de erros colocados de propósito em texto de verdade, em dez conjuntos.

| Regra | Acerto | Alcance | De onde vem |
|---|---|---|---|
| `crase` | em 27.346 parágrafos, 6 correções automáticas, as 6 certas; 1 crase certa retirada em 251 textos novos, numa citação que hoje só recebe sugestão | 119 de 119; 203 de 206 em texto novo | [v0.24](../releases/v0.24/AUDIT.md), [v0.37](../releases/v0.37/AUDIT.md) |
| `crase` antes de número, verbo e palavra sem artigo (v0.55) | como sugestão, 222 de 228 certas, junto com a regra de baixo; como correção automática reprovou duas vezes | não medido | [v0.55](../releases/v0.55/AUDIT.md) |
| `infinitive_accent` | lida junto com a de cima | não medido | [v0.55](../releases/v0.55/AUDIT.md) |
| `ainda_assim` | 46 de 46 | 29 de 29 | [v0.64](../releases/v0.64/AUDIT.md) |
| `ha_time`, com as formas da v0.64 | 47 de 48 | 23 de 32 | [v0.64](../releases/v0.64/AUDIT.md) |
| `lost_crase` | 77 de 80 | 150 de 150 | [v0.64](../releases/v0.64/AUDIT.md) |
| `plural_accent` | 57 de 57 | **38 de 150**: só com o sujeito junto do verbo ou a poucas palavras dele | [v0.65](../releases/v0.65/AUDIT.md) |
| `esta_estar` | 64 de 69 | 109 de 150 | [v0.65](../releases/v0.65/AUDIT.md) |
| `mais_mas` | 48 de 49 | 137 de 150, antes de palavras como "não", "ele" e "foi" | [v0.65](../releases/v0.65/AUDIT.md) |
| `e_is` | 13 de 14 | 60 de 150 | [v0.65](../releases/v0.65/AUDIT.md) |
| `a_ver` | 40 de 40 | 32 de 36 | [v0.65](../releases/v0.65/AUDIT.md) |
| `tras_traz` | 25 de 25 | 42 de 53 | [v0.65](../releases/v0.65/AUDIT.md) |
| `fixed_expression` | 79 de 80 | 140 de 150 | [v0.65](../releases/v0.65/AUDIT.md) |
| `verb_agreement` | 42 de 45 | **26 de 150**: só com o sujeito junto do verbo | [v0.65](../releases/v0.65/AUDIT.md) |
| `why_form` | 25 de 25; "não sei porque" (v0.77), 89 de 95 | 13 de 17 | [v0.66](../releases/v0.66/AUDIT.md), [v0.77](../releases/v0.77/PLAN.md) |
| `word_division` | 40 de 40 | 142 de 150 | [v0.66](../releases/v0.66/AUDIT.md) |
| `word_form` | 12 de 13 | não medido | [v0.66](../releases/v0.66/AUDIT.md) |
| `singular_accent` | 40 de 40 | **35 de 150**: só com o sujeito junto do verbo | [v0.66](../releases/v0.66/AUDIT.md) |
| `male_crase` | 40 de 40 | não medido | [v0.66](../releases/v0.66/AUDIT.md) |
| `onde_aonde` | 38 de 38 | 78 de 87 | [v0.66](../releases/v0.66/AUDIT.md) |
| `verb_government` | 40 de 40 | não medido | [v0.66](../releases/v0.66/AUDIT.md) |
| `look_alike` | 32 de 32 | não medido | [v0.66](../releases/v0.66/AUDIT.md) |
| `needed_agreement` | 32 de 34 | 20 de 38 | [v0.66](../releases/v0.66/AUDIT.md) |
| `ago_twice` | 29 de 29 | 123 de 150 | [v0.66](../releases/v0.66/AUDIT.md) |
| `impersonal_se` | 24 de 24 | 130 de 131 | [v0.66](../releases/v0.66/AUDIT.md) |
| `cujo_article` | 22 de 22 | 148 de 150 | [v0.66](../releases/v0.66/AUDIT.md) |
| `future_subjunctive` | 22 de 22 | 6 de 8 | [v0.66](../releases/v0.66/AUDIT.md) |
| `participle_number` | 20 de 20 | 141 de 150 | [v0.66](../releases/v0.66/AUDIT.md) |
| `hour_crase` | 14 de 14; "chego as 8h" (v0.78), 57 de 60 | **32 de 147**: só quando a frase mostra que se fala de horas | [v0.66](../releases/v0.66/AUDIT.md), [v0.78](../releases/v0.78/PLAN.md) |
| `entre_mim` | 7 de 7: medida pequena | não medido | [v0.66](../releases/v0.66/AUDIT.md) |
| `short_participle` | 3 de 3: medida pequena | não medido | [v0.66](../releases/v0.66/AUDIT.md) |
| `connective` | 78 de 80 | 97 de 150 (primeira versão da regra) | [v0.68](../releases/v0.68/PLAN.md) |
| `haver_modal` | 25 de 25 | 51 de 57 (primeira versão da regra) | [v0.68](../releases/v0.68/PLAN.md) |
| `near_word` | 58 de 61 | 35 de 40 (primeira versão da regra) | [v0.68](../releases/v0.68/PLAN.md) |
| `number_noun` | 74 de 77 | 127 de 150 (primeira versão da regra) | [v0.68](../releases/v0.68/PLAN.md) |
| `verb_first` | 23 de 25 | 10 de 15 (primeira versão da regra) | [v0.68](../releases/v0.68/PLAN.md) |
| `pronoun_case` | 2 de 2: medida muito pequena | não medido | [v0.68](../releases/v0.68/PLAN.md) |
| `hour_verb` | 1 de 1: medida muito pequena | não medido | [v0.68](../releases/v0.68/PLAN.md) |
| `missing_accent` | 195 de 200 em parágrafos escolhidos; em textos inteiros, **51 de 60** (v0.76) e **50 de 56** (v0.79): por isso é nota; "por ai" e "e ai" (v0.78), 56 de 60 | 106 de 150 | [v0.69](../releases/v0.69/PLAN.md), [v0.78](../releases/v0.78/PLAN.md) |
| `misspelling` | 128 de 133; palavras acrescentadas na v0.75, 58 de 58; "Ola" (v0.78), 2 de 2 | 91 de 150 | [v0.69](../releases/v0.69/PLAN.md), [v0.78](../releases/v0.78/PLAN.md) |
| `pronoun_place` | 80 de 80 | 115 de 150 | [v0.70](../releases/v0.70/PLAN.md), [AUDIT](../releases/v0.70/AUDIT.md) |
| `subject_comma` | 46 de 46 | 94 de 150 | [v0.70](../releases/v0.70/PLAN.md), [AUDIT](../releases/v0.70/AUDIT.md) |
| `old_hyphen` | 79 de 80 | não medido | [v0.70](../releases/v0.70/PLAN.md) |
| `old_accent` | 78 de 78, em 180 artigos | 88 de 90, em texto de fórum | [v0.94](../releases/v0.94/PLAN.md) |
| `article_gender` | 1 de 2, em 180 artigos | 59 de 61, em texto de fórum | [v0.94](../releases/v0.94/PLAN.md) |
| `typo` | 50 de 51, em 180 artigos (41 deles num só artigo) | 146 de 150, em texto de fórum | [v0.95](../releases/v0.95/PLAN.md) |
| `lost_r` | não apareceu em 180 artigos | 27 de 29, em texto de fórum | [v0.96](../releases/v0.96/PLAN.md) |
| `comma_after_joint` | 15 de 17, em 180 artigos | 32 de 34, em texto de fórum | [v0.97](../releases/v0.97/PLAN.md) |
| `which_number` | não apareceu em 180 artigos | 4 de 5, em texto de fórum | [v0.97](../releases/v0.97/PLAN.md) |
| `accent_in_context` | 162 de 164, com os outros tipos da v0.88 | não medido à parte | [v0.88](../releases/v0.88/AUDIT.md) |
| `clitic_hyphen` | 207 de 211, com os outros tipos da v0.87 | não medido à parte | [v0.87](../releases/v0.87/AUDIT.md) |
| `written_apart` | 78 de 80 | não medido | [v0.70](../releases/v0.70/PLAN.md) |
| `subject_verb` | 10 de 11 | não medido | [v0.70](../releases/v0.70/PLAN.md) |
| `pleonasm` | 5 de 5: medida pequena | não medido | [v0.70](../releases/v0.70/PLAN.md) |
| `self_agreement` | 5 de 5: medida pequena | não medido | [v0.70](../releases/v0.70/PLAN.md) |
| `verb_form` | 3 de 3: medida pequena | não medido | [v0.70](../releases/v0.70/PLAN.md) |
| `it_was_me` | 26 de 26 | não medido | [v0.72](../releases/v0.72/PLAN.md) |
| `missing_de` | 22 de 23 | não medido | [v0.72](../releases/v0.72/PLAN.md) |
| `time_where` | 53 de 58 | não medido | [v0.72](../releases/v0.72/PLAN.md) |
| `half_adverb` | 1 de 1: medida muito pequena | não medido | [v0.72](../releases/v0.72/PLAN.md) |
| `singular_crase` | 96 de 100; em textos inteiros, 14 de 14 (v0.76) e 11 de 14 (v0.79) | **29 de 150**: só quando algo diz qual é a coisa | [v0.74](../releases/v0.74/PLAN.md) |
| `long_participle` | 42 de 44 | 55 de 56 | [v0.74](../releases/v0.74/PLAN.md) |
| `tampouco` | 16 de 17 | 18 de 34 | [v0.74](../releases/v0.74/PLAN.md) |
| `distance_a` | 16 de 16 | não medido | [v0.74](../releases/v0.74/PLAN.md) |
| `owner_number` | 100 de 101 | 126 de 150 | [v0.75](../releases/v0.75/PLAN.md), [AUDIT](../releases/v0.75/AUDIT.md) |
| `subjunctive` | 60 de 63 | 44 de 44 | [v0.75](../releases/v0.75/PLAN.md), [AUDIT](../releases/v0.75/AUDIT.md) |
| `thousand_gender` | 35 de 36 | não medido | [v0.75](../releases/v0.75/PLAN.md) |
| `bastante_plural` | 24 de 25 | 55 de 85 | [v0.75](../releases/v0.75/PLAN.md), [AUDIT](../releases/v0.75/AUDIT.md) |
| `relative_preposition` | 68 de 71 | não medido | [v0.77](../releases/v0.77/PLAN.md) |
| `whose_alone` | 28 de 29 | não medido | [v0.77](../releases/v0.77/PLAN.md) |
| `same_plural` | 43 de 43 | não medido | [v0.77](../releases/v0.77/PLAN.md) |
| `sent_plural` | 11 de 11, em duas leituras; "segue os links" (v0.78), 1 de 1 na segunda leitura e nenhum de 1 na primeira | não medido | [v0.77](../releases/v0.77/PLAN.md), [v0.78](../releases/v0.78/PLAN.md) |
| `vir_form` | 5 de 5: medida pequena | não medido | [v0.77](../releases/v0.77/PLAN.md) |
| `number_clash` | 76 de 80; em textos inteiros, **12 de 14**: por isso é nota | 137 de 150 | [v0.64](../releases/v0.64/AUDIT.md), [v0.71](../releases/v0.71/PLAN.md) |
| `passive_agreement` | 29 de 31 | 24 de 27 | [v0.64](../releases/v0.64/AUDIT.md) |
| `participle_gender` | 35 de 36 | 18 de 18 | [v0.64](../releases/v0.64/AUDIT.md) |
| `double_preposition` | 74 de 80 | 147 de 150 | [v0.64](../releases/v0.64/AUDIT.md) |
| `existential_haver` | 3 de 3 nos mesmos parágrafos | 14 de 16 | [v0.33](../releases/v0.33/AUDIT.md) |
| `impersonal_fazer` | em registro formal, "fazer" e "haver" juntos estragavam 79 plurais certos de 354; agora 1 | sem caso nos dez conjuntos | [v0.33](../releases/v0.33/AUDIT.md) |
| `plural_agreement` | era 221 de 391 (57%); com a regra adotada na v0.40, 127 de 140 avisos lidos (91%); em textos inteiros, **14 de 24** (v0.71), **12 de 39** e **20 de 27** (v0.79): por isso é nota | 298 de 349 (85%), igual antes e depois; em texto publicado, perde 7 de 221 certos | [v0.38](../releases/v0.38/AUDIT.md), [v0.71](../releases/v0.71/PLAN.md) |
| `repeated_sentence` | em textos inteiros, **2 de 8**: por isso é nota | não medido | [v0.71](../releases/v0.71/PLAN.md) |
| `para_mim_infinitive` | calou 173 de 176 falsos sorteados | mantém 52 de 66 certos | [v0.36](../releases/v0.36/AUDIT.md) |
| `ter_existential` | calou 165 de 166 falsos sorteados | mantém 10 de 37 certos; é preferência, não erro | [v0.35](../releases/v0.35/AUDIT.md) |
| `tense_switch` | calou 296 de 296 falsos sorteados | mantém 11 de 16 certos | [v0.37](../releases/v0.37/AUDIT.md) |
| `repeated_word` | cerca de dois terços; em textos inteiros, **25 de 31** (v0.76) e **22 de 25** (v0.79): por isso é nota | 308 de 363 (85%) antes da v0.39, que passou a ver "disse que que há": em texto novo, 50 de 55 deslizes, com 50 de 51 avisos certos | [v0.35](../releases/v0.35/AUDIT.md), [v0.39](../releases/v0.39/PLAN_QUE.md) |
| `nos_agreement` | 1 aviso em 27.346 parágrafos, falso (um título) | **39 de 65 (60%)**: a lista de verbos é fechada | esta página |
| `daqui_ha` | 1 aviso, certo | 2 de 2 | esta página |
| `nonstandard_subjunctive` | 1 aviso, falso: o texto **falava da** palavra "seje" | 158 de 158 | esta página |
| `menas` | 1 aviso, falso pelo mesmo motivo | sem caso | esta página |
| `a_gente_plural` | nenhum aviso em texto publicado | sem caso | esta página |

**Sem medida própria:** `devido_a`, `weekday_date_mismatch`, `acronym_redefined` e `historical_spelling`. Elas entraram na conta geral dos avisos em textos inteiros, e ninguém leu uma amostra só delas.

## O que o inventário mostra

1. **O risco de estragar texto está concentrado em `crase`, `existential_haver` e `impersonal_fazer`**, que já foram conferidas em texto novo. `menas` e `nonstandard_subjunctive` corrigem sozinhas e quase não têm medida: em quase 30 mil parágrafos, cada uma falou uma vez, e as duas eram menção à palavra. Entre aspas a trava já segura.
2. **O que se perde fica calado.** `nos_agreement` deixa passar 4 em 10 erros. É escolha: uma lista de verbos não acusa em falso, mas não conjuga.
3. **O `diagnose` não é corretor ortográfico nem analisador sintático.** Da ortografia ele só vê as palavras das suas listas ("voce", "excessão"), em texto corrido. Da vírgula, só a que separa o sujeito do verbo, e nem sempre. `pleonasm`, `self_agreement` e `verb_form` foram medidos em poucos casos (três a cinco). Da regência e da concordância, só os casos da tabela acima. Para o resto existem ferramentas próprias.
4. **`plural_agreement` errou 10 de 24 avisos em textos inteiros** que ninguém tinha lido (v0.71). A regra tinha sido adotada por [decisão do mantenedor](../releases/v0.38/AUDIT.md#decisão-que-cabe-ao-mantenedor) (v0.40), depois de reprovar por um aviso. Ela continua no programa, como nota.
5. **Em texto publicado, de 9% a 13% dos avisos foram falsos.** Foram três leituras de textos inteiros que ninguém tinha lido: 58 de 460 (12,6%, v0.76), 56 de 437 (12,8%, v0.79) e 32 de 350 (9,1%, v0.79). A última dá 0,35 por 10 mil palavras. A medida anterior, de 8,4%, era otimista. O limite do projeto é 8%, e por isso ele não promete uma taxa. As causas são corrigidas depois de cada leitura, mas quase não se repetem na seguinte: a diferença entre 12,8% e 9,1% veio dos textos, não das correções ([v0.79](../releases/v0.79/PLAN.md#resultado-da-segunda-leitura-reprovou)). Artigos científicos erram mais que notícias: 18 de 97 contra 1 de 74 naquela leitura, e 83 de 573 nas duas da [v0.93](../releases/v0.93/PLAN.md#segunda-leitura-reprovada-de-novo). Na [v0.98](../releases/v0.98/PLAN.md#resultado), foram 43 de 412, ou 39 de 256 sem acento antigo e erro de digitação. Na [v0.100](../releases/v0.100/PLAN.md#resultado-da-conferência), foram 14 de 322, ou 11 de 194 sem esses dois tipos. Em texto que ninguém revisou, foram 4 em 300. Desde a v0.100, cada aviso diz em `trust` e `record` quanto o seu tipo já errou.
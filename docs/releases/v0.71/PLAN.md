# Plano da v0.71: quantos avisos falsos o `diagnose` dá em texto publicado

Aberta em 27/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de ler os textos da conferência.

## O problema

Desde a v0.55 cada versão trouxe regras novas, e cada regra foi medida sozinha. Faltava a conta de quem usa: num texto que alguém já revisou e publicou, quantos avisos aparecem, e quantos estão errados?

## O que a leitura mostrou

Passei a v0.70 em 5.487 textos publicados que o projeto já conhecia: artigos científicos, notícias, discursos e reportagens, 2,1 milhões de palavras. Saíram 852 avisos, ou 4 em cada 10 mil palavras. Li todos.

A grande maioria aponta descuidos que estão mesmo no texto publicado: "a a Polícia Federal", "do órgãos", "em relação as demais", "devido o tratamento". As 24 correções automáticas estavam certas. Cerca de 55 avisos, perto de 6%, eram falsos ou inúteis. Quase todos vinham de poucas causas:

| Aviso | Falsos | Causa | O que mudou |
|---|---|---|---|
| `acronym_redefined`, tido como grave | 10 de 10 | via duas definições onde só mudava um acento, um plural ou uma palavra a mais: "Liga (Moçambicana) dos Direitos Humanos (LDH)" | só avisa quando as duas dizem coisas diferentes |
| `repeated_sentence` | cerca de 15 de 46 | legendas, chaves e notas de tabela, que se repetem de propósito | cala nelas; um trecho inteiro repetido vira um aviso só, e não um por frase |
| `ter_existential` | 10 de 15 | "tem gente que…" na fala de um entrevistado | cala dentro de aspas |
| `plural_agreement` | 8 de 81 | palavra de outra língua, "as micro e pequenas empresas", "e os proíbe de entrar" | cala nos três casos |
| `repeated_word` | 5 de 59 | "A. sexdens sexdens", a letra de uma lista ("e e)"), nome entre aspas, frase em inglês | cala nos quatro |
| `missing_accent` | 3 de 117 | "o que os angustia", "as distancia das outras", palavra partida ("p so") | cala nos dois casos |
| `written_apart` | 3 de 59 | "tanto no pré quanto no pós", "pós tal intervenção" | cala antes de palavra gramatical |
| `tense_switch` | 3 de 3 | resposta entre aspas depois da narração | cala nesse caso; os outros dois continuam |
| `number_clash` | 1 de 39 | "da libras", a língua de sinais | cala |

O programa também passou a reconhecer trechos em espanhol, e trechos em inglês dentro de listas, e não confere neles a gramática do português.

Esses textos serviram para achar as causas. Por isso não servem de prova.

## Conferência

`scripts/v071_build_published_corpora.py` sorteia **textos inteiros** que nenhuma rodada leu: 300 reportagens da Global Voices, 90 artigos da SciELO processados em 2026, discursos da Câmara de 2025 e 2026 e as páginas da Wikinotícias que sobraram. O sorteio não olha o texto. `scripts/experiments/v071_published.py` passa o `diagnose` em tudo.

Leio todos os avisos, se forem até 600. Se passarem disso, leio 400 sorteados e, além deles, todas as correções automáticas e todos os avisos graves.

Conta como **falso** o aviso em que o texto está certo como está, ou em que o descuido existe mas a forma oferecida está errada. Grafia de Portugal e grafia de antes de 2009 não contam como falso quando o aviso diz a regra brasileira de hoje. Caso duvidoso conta como falso.

### Critérios

1. No máximo **8%** de avisos falsos, e no máximo **0,4** por 10 mil palavras.
2. Correção automática errada: **zero**.
3. Nenhum tipo com dez avisos ou mais passa de **10%** de falsos. O que passar é corrigido na causa e medido de novo em textos novos, ou sai.
4. Dos avisos da v0.70 que somem na v0.71, leio todos: no máximo **10%** podiam ter ficado. Um trecho repetido que virou um aviso só não conta como sumiço.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.70, na mediana de seis medidas, três em cada ordem.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

## Resultado da primeira conferência: reprovou

Foram 1.104 textos inteiros que ninguém tinha lido, com 1.056.383 palavras: 300 reportagens, 90 artigos, 480 notícias e 234 discursos. A v0.71 deu 398 avisos, e li todos.

| Critério | Limite | Resultado | |
|---|---|---|---|
| 1. avisos falsos | 8%, e 0,4 por 10 mil palavras | 68 de 398, ou **17%**; 0,64 por 10 mil | reprovou |
| 2. correção automática errada | zero | zero, em 5 | passou |
| 3. tipo com dez avisos ou mais | 10% de falsos | seis passaram do limite | reprovou |
| 4. avisos da v0.70 que somem | 10% podiam ter ficado | 1 de 55 | passou |

Nos textos conhecidos eu tinha contado 6%. A diferença tem duas razões: desta vez caso duvidoso contou como falso, e as reportagens traziam coisas que os outros textos não tinham.

| Aviso | Falsos | Causa | O que mudou |
|---|---|---|---|
| `repeated_sentence` | 22 de 23 | "Este post faz parte da nossa cobertura", refrão, nome de quem fala, trecho citado de novo | pede 18 palavras ou mais, ou 10 a até três frases de distância; cala quando uma das duas está entre aspas. Das 69 repetições dos textos conhecidos, as úteis eram as longas |
| `repeated_word` | 10 de 35 | "bunga bunga", "toc toc", "wakka wakka", "*sapiens sapiens*" | a palavra repetida tem de existir no português de hoje, ou outra regra tem de conhecê-la |
| `plural_agreement` | 5 de 20 | "os offline", "os top 10", "teriam, provavelmente, os responsabilizado", um nome próprio | cala nos quatro |
| `number_clash` | 4 de 18 | "do cosmos" | "cosmos" e outras quatro palavras em -s são singulares, como mostra a contagem em 250 mil parágrafos |
| `pronoun_place` | 4 de 19 | "Me ajudou", na fala de alguém | cala dentro de aspas |
| `written_apart` | 3 de 20 | nome de disco; "pós segundo surto" | cala nos dois |
| `nos_agreement` | 3 de 3 | "para todos nós era"; "nós sabe", na fala de alguém | cala nos dois |
| `missing_accent` | 4 de 86 | "isso nos distancia", "Amaral republica", palavra partida, tétum | cala nos três primeiros |
| `old_hyphen` | 4 de 48 | "antivirus" sem acento; "anti-meio ambiente"; "co-ação" | oferece "antivírus"; cala nos outros |

Outros tipos tinham um ou dois falsos cada. Nos textos da conferência, os consertos calaram 57 dos 68 falsos, deram a forma certa a outros dois e não calaram nenhum aviso certo. Agora esses textos são conhecidos e não provam mais nada.

## Segunda conferência

Congelada neste commit, antes de baixar os textos. `v071_build_published_corpora.py <estrato> second` continua os mesmos sorteios de onde pararam: mais 300 reportagens, 90 artigos, até 480 notícias e os discursos de outros 300 deputados. Os critérios e o jeito de contar são os mesmos. Se o critério 1 reprovar de novo, a versão sai sem a afirmação de quantos avisos são falsos, com o número medido escrito nos limites; o tipo que passar de 10% com dez avisos ou mais sai do programa ou vira nota sem sugestão.

## Resultado da segunda conferência: reprovou por pouco

Foram 1.298 textos inteiros, com 1.167.243 palavras: 300 reportagens, 90 artigos, 480 notícias e 428 discursos. A v0.71 deu 418 avisos, contra 474 da v0.70, e li todos.

| Critério | Limite | Resultado | |
|---|---|---|---|
| 1. avisos falsos | 8%, e 0,4 por 10 mil palavras | 35 de 418, ou **8,4%**; 0,30 por 10 mil | reprovou no primeiro número |
| 2. correção automática errada | zero | nenhuma correção automática nesses textos | passou |
| 3. tipo com dez avisos ou mais | 10% de falsos | `plural_agreement`, 10 de 24; `number_clash`, 2 de 14 | reprovou |
| 4. avisos da v0.70 que somem | 10% podiam ter ficado | 4 de 56 | passou |

Vale o que estava combinado antes de baixar os textos:

- **A versão não afirma que os avisos falsos ficam abaixo de um limite.** Os limites trazem o número medido.
- **`plural_agreement` e `number_clash` viram nota**: apontam o lugar, não oferecem forma, não corrigem sozinhos e não pedem edição.
- `repeated_sentence` teve 6 falsos em 8 avisos. São menos de dez, e o critério não o alcança, mas também vira nota.

Outros tipos com dez avisos ou mais: `old_hyphen` 1 falso em 137, `missing_accent` 2 em 54, `crase` 0 em 41, `written_apart` 1 em 25, `repeated_word` 1 em 17, `pronoun_place` 1 em 13, `plural_accent` 0 em 12.

Corrigi depois as causas que tinham conserto claro: "ao desaparecer, as interrompera", "das zero horas", "um aumento no daquelas que", "para que a ministra desse evidências", "cheias de manha", "o percurso substancia", "condenou a muitos anos de prisão", "falta muitas vezes o apoio", "dia pós dia", "assim e assado". Nesses mesmos textos, 20 dos 35 falsos somem, um ganha a forma certa e nenhum aviso certo se perde. Isso não é medida: os textos já eram conhecidos.

## Qualificação

| critério | limite | resultado |
|---|---|---|
| 1. avisos falsos | 8%, e 0,4 por 10 mil palavras | **8,4%: reprovou**; 0,30 por 10 mil, dentro do limite |
| 2. correção automática errada | zero | zero |
| 3. tipo com dez avisos ou mais | 10% de falsos | dois passaram do limite e viraram nota |
| 4. avisos da v0.70 que somem | 10% podiam ter ficado | 4 de 56 |
| 5. tempo do `diagnose` | +5% | entre 1% a menos e igual, em duas medidas |
| 6. suíte inteira; nada corrigido sozinho | — | passa |

A versão sai como o plano previa para este caso: sem afirmar que os avisos falsos ficam abaixo de um limite.

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Os textos são publicados, e por isso têm poucos descuidos: a conta não diz quantos avisos falsos saem num rascunho de estudante, nem quantos descuidos passam calados.

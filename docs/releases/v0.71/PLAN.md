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

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Os textos são publicados, e por isso têm poucos descuidos: a conta não diz quantos avisos falsos saem num rascunho de estudante, nem quantos descuidos passam calados.

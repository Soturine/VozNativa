# Plano da v0.76: quantos avisos falsos o `diagnose` dá hoje em texto publicado

Aberta em 28/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de baixar os textos da conferência.

## O problema

A v0.71 mediu os avisos falsos em textos inteiros que alguém já tinha revisado: 17% na primeira conferência e 8,4% na segunda, com limite de 8%. A versão saiu sem afirmar que os avisos falsos ficavam abaixo do limite. Depois dela entraram quatro grupos de regras (v0.72, v0.74 e v0.75 no `diagnose`), cada um medido sozinho, em parágrafos escolhidos por ter a forma procurada. Falta refazer a conta em textos inteiros.

## O que os textos conhecidos mostram

Rodei o programa de hoje nos 2.402 textos das duas conferências da v0.71. Saíram 802 avisos. Dos 103 falsos de então, no máximo 26 continuam. Entre os 63 avisos novos, 5 eram falsos:

| Aviso | Causa | O que mudou |
|---|---|---|
| `singular_crase` | "adotou como referência a multiplicação", "tomar como apoio a própria língua" | cala: a palavra depois de "como" não pede o "a" |
| `singular_crase` | "pesquisas que referem a latência" | "referir" só pede "a" com "se" |
| `singular_crase` | "caso contrário a candidatura seria proibida" | cala |
| `subjunctive` | "Caso é sem gravidade", título de notícia | sem sujeito e sem vírgula adiante, "caso" é o nome |
| `acronym_redefined`, dos antigos | "Fonds monétaire international (FMI)" | outra língua não é outro sentido da sigla |
| `repeated_sentence`, dos antigos | lista de abreviaturas embaixo de cada tabela; verso repetido | cala |

Nesses textos, os consertos calaram 10 avisos, todos falsos. Isso não é medida: os textos já eram conhecidos.

## Conferência

`scripts/v071_build_published_corpora.py <estrato> third` continua os mesmos sorteios de onde a segunda conferência parou: mais 300 reportagens da Global Voices, 90 artigos da SciELO, até 480 notícias da Wikinotícias e os discursos dos deputados que faltam na lista. O sorteio não olha o texto. `scripts/experiments/v071_published.py --third` passa o `diagnose` em tudo.

Leio todos os avisos, se forem até 600. Se passarem disso, leio 400 sorteados e, além deles, todas as correções automáticas e todos os avisos graves.

Conta como **falso** o aviso em que o texto está certo como está, ou em que o descuido existe mas a forma oferecida está errada. Grafia de Portugal e grafia de antes de 2009 não contam como falso quando o aviso diz a regra brasileira de hoje. Caso duvidoso conta como falso. É o mesmo jeito de contar da v0.71.

### Critérios

1. No máximo **8%** de avisos falsos, e no máximo **0,4** por 10 mil palavras.
2. Correção automática errada: **zero**.
3. Nenhum tipo com dez avisos ou mais passa de **10%** de falsos. O que passar é corrigido na causa e medido de novo em textos novos, ou vira nota sem sugestão.
4. Dos avisos da v0.71 que somem hoje nesses textos, leio todos: no máximo **10%** podiam ter ficado.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.75.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Se o critério 1 passar, os documentos podem dizer o número medido como resultado dentro do limite, com o intervalo de 95%. Se reprovar, os limites trazem o número medido, como na v0.71, e a causa mais comum é corrigida sem nova afirmação.

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Os textos são publicados, e por isso têm poucos descuidos: a conta não diz quantos avisos falsos saem num rascunho de estudante, nem quantos descuidos passam calados.

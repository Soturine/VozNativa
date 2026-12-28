# Plano da v0.79: baixar os avisos falsos em texto publicado, e medir

Aberta em 28/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de abrir qualquer texto da conferência.

## O problema

A [v0.76](../v0.76/PLAN.md) contou 12,6% de avisos falsos em textos inteiros já publicados, com limite de 8%. Ela corrigiu as causas, mas não ganhou uma segunda medida da taxa. Depois vieram as regras da v0.77 e da v0.78. Ninguém sabe qual é a taxa de hoje.

## O que os textos conhecidos mostram

Nos 3.481 textos das três leituras anteriores, a v0.78 dá 1.215 avisos. Dos já lidos, 33 são falsos. Li também os 73 que não estavam nas listas antigas: um é duvidoso. **Isso não é medida**, porque as regras foram corrigidas olhando para esses textos.

| Aviso que sobrava | Causa | O que mudou |
|---|---|---|
| `repeated_sentence` | "Cury destaca que:" seguido do mesmo trecho citado antes; a tradução de uma postagem repetida | cala quando a linha de cima anuncia uma citação |
| `tense_switch` | "Então, ele perde numa ponta"; a fala que vem depois de "disse:" | "então" com vírgula conclui, não conta o tempo; depois de dois-pontos começa a fala de alguém |
| `old_hyphen` | "Atividades Agro-marítimas em Portugal", título de livro | título com maiúsculas é copiado como está |
| `pronoun_place` | "Me di cuenta de que a muchas personas les pasa" | olha mais palavras antes de tomar a frase por português |

Saem 9 avisos nesses textos: 8 falsos e um certo ("relator para Execuções Extra-judiciais da Organização das Nações Unidas").

## Conferência

Os textos são os do sorteio `fourth` de `scripts/v071_build_published_corpora.py`: 300 reportagens, 480 notícias e 90 artigos científicos. Discursos não há mais. A v0.76 lê neles só três tipos de aviso, com o código dela, e **nenhum conserto que saia daquela leitura entra na v0.79 antes desta medida**.

`scripts/experiments/v071_published.py <saída> --fourth` passa o `diagnose` em tudo. Leio todos os avisos, se forem até 600. Se passarem disso, leio 400 sorteados e, além deles, todas as correções automáticas e todos os avisos graves.

Conta-se como nas leituras anteriores: é **falso** o aviso em que o texto está certo como está, ou em que o descuido existe mas a forma oferecida está errada. Grafia de Portugal e grafia de antes de 2009 não contam como falso quando o aviso diz a regra brasileira de hoje. Caso duvidoso conta como falso.

### Critérios

1. No máximo **8%** de avisos falsos, e no máximo **0,4** por 10 mil palavras.
2. Correção automática errada: **zero**.
3. Nenhum tipo com dez avisos ou mais passa de **10%** de falsos.
4. Avisos da v0.78 que somem nesses textos: leio todos, e no máximo **10%** podiam ter ficado.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.78.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Se o critério 1 ou o 3 reprovar, há **uma** segunda tentativa, com os textos do sorteio `fifth`, depois de corrigidas as causas. Vale o número da segunda, e o da primeira fica escrito ao lado. Se reprovar de novo, os documentos dizem o número medido e a versão não promete nada.

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Textos publicados têm poucos descuidos: a conta não diz quantos avisos falsos saem num rascunho.

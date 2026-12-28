# Plano da v0.78: "Ele nao veio.", "agente vai", "por ai", "esta tudo certo"

Aberta em 28/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O problema

Muita gente cola no programa uma frase só: um recado, um pedido, a legenda de uma foto. Desde a v0.69, o programa só sugere o acento que falta em **texto corrido**, porque numa linha solta a palavra pode ser de um título em espanhol ou de um nome. Uma frase sozinha não tem vizinhas que mostrem em que língua ela está, e por isso "Ele nao veio." e "Ele mudou o intinerário." passavam sem aviso.

De 55 mensagens curtas com um descuido que escrevi para esta rodada, 40 ficavam sem a sugestão certa. Com as regras novas eram 4; sem as duas que falharam na conferência, são 6.

## O que muda

**A frase sozinha.** Quando o texto é uma frase só, fechada por ponto, exclamação ou interrogação, o programa sugere o acento e a grafia se todas as outras palavras forem do português que ele conhece, e nenhuma for própria do espanhol ou do inglês. "La historia politica." e "So what?" continuam sem aviso.

**Como se escreve em mensagem.**

| No texto | Sugestão | Tipo |
|---|---|---|
| Chego amanhã **as** 8h. | às | `hour_crase` |
| Ele anda por **ai**. | aí | `missing_accent` |
| **Segue** os arquivos da semana. | Seguem | `sent_plural` |
| **Ola** Maria, tudo bem? **Abracos**. | Olá, Abraços | `misspelling` |

"Agente vai sair cedo" e "Esta tudo certo com a entrega" estavam nesta tabela, falharam na conferência e ficaram fora.

O programa se cala onde a frase pode estar certa: "a loja abre até as 22h", "eu peco por excesso", "Ola Toivonen marcou dois gols", "segue as regras da casa".

Nos 2.402 textos inteiros já conhecidos, que alguém revisou antes de publicar, as regras deram dois avisos novos, os dois certos ("saindo por ai a processar cada pessoa").

## Conferência

`scripts/experiments/v078_messages.py collect --split conf` lê os dois arquivos de conversa e os seis de artigos da Wikipédia de 01/12/2026, em um terço das páginas (número divisível por três), sem as páginas de que alguma rodada guardou trecho, da v0.50 à v0.77. Guarda duas coisas:

- **frases curtas** das conversas, de 3 a 12 palavras, sorteadas pelo lugar que ocupam, e não pelo que dizem: até 6.000, cada uma entregue sozinha ao programa;
- **parágrafos** com um dos jeitos de escrever da tabela, escolhidos pelas próprias regras.

`foreign` colhe 250 frases curtas em cada uma de seis línguas (espanhol, italiano, francês, latim, catalão e inglês), do começo de artigos sorteados pela própria Wikipédia.

Leio até **60** achados de cada tipo em cada conjunto, um por página, e só o que a v0.77 não dizia.

### Critérios

1. Cada tipo, em cada conjunto: no máximo **10%** de achados errados. O que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`). Caso duvidoso conta como errado.
2. Tipo com menos de dez achados num conjunto: fica só se **todos** estiverem certos, e a página das regras diz que a medida é pequena.
3. Frases em outra língua com alguma sugestão que a v0.77 não dava: no máximo **1%** das 1.500.
4. Alcance: em 1.000 das frases curtas em que o programa não aponta nada, tiro todos os acentos. A v0.78 tem de apontar **mais** frases que a v0.77. O número é publicado, seja qual for.
5. Forma oferecida que, aplicada, faz o `compare` reprovar o texto: **zero**, fora de citação, em todos os achados novos dos dois conjuntos.
6. Achado da v0.77 que some sem outro no lugar: **zero**.
7. Tempo do `diagnose`: no máximo **5%** a mais que na v0.77, na mediana de seis medidas, três em cada ordem.
8. A suíte inteira passa, e nada passa a ser corrigido sozinho.

## Resultado da primeira conferência: dois tipos falharam

4.731 frases curtas, 98 parágrafos e 1.500 frases em outras línguas. Li os achados que a v0.77 não dizia, um por página.

| | Errados | |
|---|---|---|
| frase curta sozinha | 0 de 1 | quase nada a apontar: essas frases já vinham com acento |
| "as 8h" | 2 de 29 | 7% |
| "por ai", "e ai" | 1 de 43 | 2% |
| **"agente vai"** | **1 de 5** | **menos de dez, e nem todos certos: falhou** |
| **"segue os arquivos"** | **1 de 1** | **falhou** |
| "esta tudo certo", "Ola", "Abracos" | nenhum achado | não medidos |
| frases em outra língua com sugestão nova | 0 de 1.500 | |
| alcance sem acento nenhum: v0.77 e v0.78 | 481 e 534 de 1.000 | |

Os quatro erros: "marcado paras as 18 horas", uma variável de matemática ("e ai seu comprimento"), uma frase que discutia a palavra "agente" e "a afinação mais usada, chamada de natural, segue as notas". O programa agora se cala nos quatro casos. "Segue" só é apontado quando abre a frase, ou depois de uma saudação curta.

A segunda tentativa (`--split second`) lê os outros dois terços das páginas, porque a primeira achou poucos casos dos tipos raros. Os critérios são os mesmos, com um a mais: o tipo que não tiver **nenhum** achado nem na segunda **sai**.

## Resultado da segunda conferência: três tipos passaram, dois saíram

6.000 frases curtas, 179 parágrafos e 1.500 frases em outras línguas, em textos que a primeira não usou.

| | Errados | | |
|---|---|---|---|
| "as 8h" | 3 de 60 | 5% | passou |
| "por ai", "e ai" | 4 de 60 | 7% | passou |
| "segue os links" | 0 de 1 | — | passou pelo critério 2; na primeira, o único achado estava errado |
| frase curta sozinha: acento e "Ola" | 0 de 3 | — | passou pelo critério 2, com medida muito pequena |
| "agente vai" | 1 de 3 | — | falhou de novo: **saiu** |
| "esta tudo certo" | 1 de 6 | — | falhou: **saiu** |
| frases em outra língua com sugestão nova | 0 de 1.500 | | passou |
| alcance sem acento nenhum: v0.77 e v0.78 | 473 e 528 de 1.000 | | passou |

"Esta tudo certo" não teve achado na primeira conferência, e por isso esta foi a única leitura dele. Pelos critérios caberia outra tentativa, mas parágrafos de duas coletas só deram seis achados, e o errado ("Esta bem-sucedida insurreição") é frase comum em texto publicado. A regra antiga de `esta_estar` continua.

Os erros dos tipos que ficaram: "ronda as 5 horas", "excede as 14 horas", "compreendiam as 20h", os nomes de letras "ae e ai", uma variável de matemática e dois casos duvidosos ("e ai estudar", "E ai Deus!"). O programa se cala agora em todos, menos em "e ai estudar". Isso foi corrigido depois da leitura, e por isso os números de cima não mudam.

As 165 formas que o programa ainda oferece nesses textos, postas no lugar e comparadas com o texto de origem, não reprovaram nenhuma vez. Nenhum achado da v0.77 sumiu.

**O acento que falta sai como nota.** Depois desta conferência, a [v0.76](../v0.76/PLAN.md#segunda-leitura) mediu `missing_accent` em textos inteiros: 9 falsos em 60, acima do limite de 10%. O tipo inteiro virou nota, e isso vale também para a frase sozinha e para "por ai". O aviso mostra o lugar e diz a forma na mensagem, mas não a traz pronta para aplicar.

## Qualificação

| critério | limite | resultado |
|---|---|---|
| 1. achados errados, por tipo | 10% | "as 8h" 5%, "por ai" e "e ai" 7% |
| 2. tipo com menos de dez achados | todos certos | "segue os links" 1 de 1, frase curta 3 de 3; "agente vai" e "esta tudo certo" reprovaram e saíram |
| 3. frases em outra língua com sugestão nova | 1% | zero, em 1.500 |
| 4. alcance sem acento nenhum | maior que o da v0.77 | 528 contra 473, de 1.000 |
| 5. forma oferecida que faz o `compare` reprovar, fora de citação | zero | zero, em 165 |
| 6. achado da v0.77 que some sem outro no lugar | zero | zero |
| 7. tempo do `diagnose` | +5% | 0,6% a menos |
| 8. suíte inteira; nada corrigido sozinho | — | passa |

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Conversa de editores da Wikipédia não é conversa de WhatsApp: lá quase não há "vc", "blz" nem frase sem ponto, e frase sem ponto continua sem a sugestão de acento.

# Plano da v0.78: "Ele nao veio.", "agente vai", "por ai", "esta tudo certo"

Aberta em 28/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O problema

Muita gente cola no programa uma frase só: um recado, um pedido, a legenda de uma foto. Desde a v0.69, o programa só sugere o acento que falta em **texto corrido**, porque numa linha solta a palavra pode ser de um título em espanhol ou de um nome. Uma frase sozinha não tem vizinhas que mostrem em que língua ela está, e por isso "Ele nao veio." e "Ele mudou o intinerário." passavam sem aviso.

De 55 mensagens curtas com um descuido que escrevi para esta rodada, 40 ficavam sem a sugestão certa. Com as regras novas, são 4.

## O que muda

**A frase sozinha.** Quando o texto é uma frase só, fechada por ponto, exclamação ou interrogação, o programa sugere o acento e a grafia se todas as outras palavras forem do português que ele conhece, e nenhuma for própria do espanhol ou do inglês. "La historia politica." e "So what?" continuam sem aviso.

**Como se escreve em mensagem.**

| No texto | Sugestão | Tipo |
|---|---|---|
| **Agente** vai sair cedo. | A gente | `word_division` |
| Chego amanhã **as** 8h. | às | `hour_crase` |
| Ele anda por **ai**. | aí | `missing_accent` |
| **Esta** tudo certo com a entrega. | Está | `esta_estar` |
| **Segue** os arquivos da semana. | Seguem | `sent_plural` |
| **Ola** Maria, tudo bem? **Abracos**. | Olá, Abraços | `misspelling` |

O programa se cala onde a frase pode estar certa: "segundo a polícia, agente não estava armado", "a loja abre até as 22h", "eu peco por excesso", "Ola Toivonen marcou dois gols", "segue as regras da casa".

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

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Conversa de editores da Wikipédia não é conversa de WhatsApp: lá quase não há "vc", "blz" nem frase sem ponto, e frase sem ponto continua sem a sugestão de acento.

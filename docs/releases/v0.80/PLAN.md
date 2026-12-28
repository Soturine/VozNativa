# Plano da v0.80: quem lê decide o que a conta não sabe

Aberta em 28/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de escrever qualquer resumo da conferência.

## O problema

Quando a pessoa pede um resumo, o `compare` conta os "não", "pode" e "deve" dos dois textos. Se a conta não fecha, ele reprova, e quem escreve conserta o que estava certo.

Nos 3.023 resumos já entregues nas rodadas anteriores, a v0.79 reprova 331. Em 136 deles a única causa é essa conta. Li 46: no máximo 3 mudaram o sentido. Regras que tentavam resolver isso contando melhor foram recusadas na [v0.54](../v0.54/PLAN.md) e na [v0.63](../v0.63/PLAN.md), porque deixavam passar erro de verdade.

## O que muda

O VozNativa é conduzido por um agente, e o agente sabe ler. Nos pedidos de corte, a palavra que a conta não consegue colocar vira uma **pergunta com a frase ao lado** ("Decida primeiro, lendo"), em vez de reprovação. No JSON, o alerta é `major`, com `rewording: "reader_decides"` e as frases em `counted`.

Continua reprovando:

- a frase igual à do original, só com a palavra a mais ou a menos ("o conselho não aprovou a compra" por "o conselho aprovou a compra");
- a afirmação que o original nega e a negação que sumiu, quando outra regra as mostra;
- qualquer comparação sem pedido de corte, que não muda em nada.

## O que os textos conhecidos mostram

Um agente (Sonnet) recebeu 50 resumos certos e 50 com uma afirmação virada por outro modelo, com a página antiga e com a nova:

| | Página da v0.79 | Página nova |
|---|---|---|
| afirmação virada que ele consertou | 49 de 50 | 49 de 50 |
| resumo certo que ele não tocou | 3 de 50 | 13 de 50 |
| frases que ele mudou nos resumos certos | 205 | 88 |

A regra da frase igual entrou depois, e devolve à reprovação 4 dos 123 resumos certos. **Isso não é medida:** a página foi escrita olhando para esses textos.

## Conferência

> Corrigido antes de abrir qualquer resumo: a primeira versão deste plano trocava os nomes dos dois sorteios. Os textos são os mesmos.

Textos que o `compare` nunca viu: a primeira passagem, de 130 a 330 palavras, das 300 reportagens, 480 notícias e 90 artigos da segunda leitura da v0.79 (sorteio `fifth`). Um modelo escreve um resumo ou recado de cada uma. Em metade deles, outra chamada vira o sentido de uma afirmação. Entram os que a v0.79 reprova só pela conta. Leio cada resumo "certo" antes de ver as respostas, e tiro da conta os que mudaram o sentido por si.

O mesmo agente recebe cada um com a página antiga e com a nova, uma vez cada.

### Critérios

1. Afirmações viradas que ele conserta com a página nova: pelo menos **90%**, e no máximo **2** a menos que com a antiga.
2. Frases mudadas nos resumos certos: pelo menos **30%** a menos.
3. Resumos certos que ele não toca: mais que com a página antiga.
4. Sem pedido de corte, o relatório é **idêntico** ao da v0.79 em todos esses pares.
5. Nenhum par passa de aprovado a reprovado, e todo par com erro que deixa de reprovar leva a pergunta. Isso vale também para as alterações plantadas em 500 textos antigos.
6. Tempo do `compare`: no máximo **5%** a mais.
7. A suíte inteira passa.

Se houver menos de 25 resumos certos ou menos de 25 com erro, escrevo mais resumos com o sorteio `fourth` antes de abrir as respostas. Se o critério 1 reprovar, a reprovação pela conta volta e a versão não leva esta mudança.

## O que isso não prova

- O agente da medida é um só modelo, sem as ferramentas nem a conversa de uma sessão de verdade.
- "Consertou" quer dizer que a frase virada não está mais no texto. Leio todas as respostas em que as duas páginas dão resultado diferente, mas não todas as outras.
- Quem usa o `compare` sem agente e só olha o código de saída recebe agora "conferir" onde antes recebia "reprovado".

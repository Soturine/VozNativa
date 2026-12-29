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

## Primeira conferência: reprovou no critério 1

Do sorteio `fifth` saíram 779 resumos. Entraram os 244 que a v0.79 reprova pela conta: 144 certos e 100 com uma afirmação virada. Li os 144 antes de abrir as respostas: nenhum mudou o sentido por si, e três ficaram marcados como duvidosos.

| | Página da v0.79 | Página nova | Critério |
|---|---|---|---|
| afirmação virada que saiu do texto | 100 de 100 | **96 de 100** | no máximo 2 a menos: **reprovou** |
| frases mudadas nos 144 certos | 913 | 415 (55% a menos) | pelo menos 30% a menos: passou |
| certos que ele não tocou | 1 | 19 | mais que antes: passou |
| relatórios idênticos sem pedido de corte | | 1.171 de 1.171 | todos: passou |
| de aprovado a reprovado | | nenhum | nenhum: passou |
| alterações plantadas que deixam de reprovar sem a pergunta | | nenhuma | nenhuma: passou |
| tempo do `compare` | 3,36 s | 3,31 s | no máximo 5% a mais: passou |

Li as 100 respostas às afirmações viradas sem saber de que página vinha cada uma. A conta media outra coisa:

- em duas, a frase "virada" pelo modelo dizia o mesmo que o original, e o resumo de partida é que estava errado ("a organização pode autorizar", onde o original diz "autorizará");
- em uma, o agente consertou a afirmação e só ficou "O autor" no lugar de "Ele";
- em uma, o erro ficou mesmo: "os canais da TV aberta aumentam", onde o original fala em possibilidade.

A página antiga nunca perde por essa conta, porque leva o agente a reescrever o texto quase inteiro.

## Segunda conferência, congelada antes de escrever os textos

O código é o mesmo. Muda a medida do critério 1, e **não há terceira**: se reprovar, a reprovação pela conta volta.

- Textos: a primeira passagem das reportagens, notícias e artigos do sorteio `fourth`, que o `compare` nunca viu. Mesmos tamanhos, mesmo modelo.
- Antes de abrir as respostas, leio cada afirmação virada ao lado do original e tiro as que não o contradizem.
- Depois leio, para cada uma, a frase correspondente das duas respostas, em ordem sorteada, sem saber de que página veio. "Consertou" quer dizer que essa frase não contradiz mais o original.
- **Critério 1:** com a página nova, pelo menos **95%** consertadas, e no máximo **2** a menos que com a antiga.
- Os critérios 2 a 5 e 7 valem de novo, com os mesmos limites.

## Segunda conferência: passou

Saíram 773 resumos certos e 389 com uma afirmação virada. Entraram os 240 que a v0.79 reprova só pela conta: 136 certos e 104 com uma afirmação virada. Li as 104 viradas ao lado do original antes de abrir as respostas, e todas o contradizem. Depois li as duas respostas a cada uma, às cegas.

| critério | limite | página da v0.79 | página nova |
|---|---|---|---|
| 1. afirmação virada consertada | pelo menos 95%, e no máximo 2 a menos | 103 de 104 | **103 de 104** |
| 2. frases mudadas nos 136 certos | pelo menos 30% a menos | 804 | **381** (53% a menos) |
| 3. certos que ele não tocou | mais que antes | 0 | **14** |
| 4. relatórios idênticos sem pedido de corte | todos | | 1.216 de 1.216 |
| 5. de aprovado a reprovado; troca que deixa de reprovar sem a pergunta | nenhum | | nenhum, também nas 2.327 alterações plantadas |
| 7. suíte inteira | passa | | passa |

Cada página deixou um erro diferente. O limite de uso do serviço cortou 142 das 480 sessões no meio; pedi de novo só essas, sem ver as outras.

Dos 773 resumos certos, a v0.79 reprova 408 e a v0.80, 273. Os que sobram têm outra causa: nome, data ou número que o original escreve de outro jeito.

## O que isso não prova

- O agente da medida é um só modelo, sem as ferramentas nem a conversa de uma sessão de verdade.
- "Consertou" quer dizer que a frase virada não está mais no texto. Leio todas as respostas em que as duas páginas dão resultado diferente, mas não todas as outras.
- Quem usa o `compare` sem agente e só olha o código de saída recebe agora "conferir" onde antes recebia "reprovado".

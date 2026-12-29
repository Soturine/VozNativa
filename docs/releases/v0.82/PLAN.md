# Plano da v0.82: quem é acusado ainda não foi condenado

Aberta em 28/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de sortear os textos da conferência.

## O problema

Até a v0.81, o `compare` não dizia nada destas trocas, nem mesmo sem pedido de corte:

| Original | Texto |
|---|---|
| é **acusado** de desviar dinheiro | é **culpado** de desviar dinheiro |
| é **acusado** de desviar dinheiro | **desviou** dinheiro |
| o **suposto** crime | o crime |
| preso por **suspeita** de furto | preso por furto |

É o erro que mais prejudica alguém num texto, e estava na fila como raro (N15), porque só se procurava em textos já entregues.

## O que muda

- `accusation_settled`: a pessoa que o original dá como acusada aparece como culpada, condenada ou criminosa. Reprova quando o original não condena ninguém; quando condena alguém, é pergunta.
- `allegation_dropped`: o que o original conta como suspeita, acusação ou suposição aparece como fato. É sempre uma pergunta para quem lê.

Não há alerta quando a frase ainda mostra a dúvida ("suspeito de", "segundo a denúncia", "teria", "nega"), quando o próprio original conta aquilo como fato, ou quando a pessoa foi condenada nele.

De passagem: na página do `--plain`, o aviso de palavra trocada pela contrária saía com aspas dobradas. Corrigido.

## O que os textos conhecidos mostram

Em 3.547 resumos e recados já conhecidos, 593 falam de acusação. A regra avisa em 5, e li os 5: são perdas de verdade ("preso sob a acusação de vender sentenças" virou "preso por vender sentenças"). Com a ressalva tirada por programa em frases publicadas, ela vê 106 de 120 trocas de "acusado" por "culpado", 109 de 120 por "condenado", 82 de 104 "supostamente", 74 de 120 "suposto" e 78 de 120 "suspeita de". **Isso não é medida:** a regra foi escrita olhando para esses textos.

## Conferência

240 trechos de reportagens da Global Voices em Português (CC BY 3.0) que nenhuma rodada usou, entre as que têm alguma palavra de acusação, numa lista mais larga que a da regra. Um modelo (Sonnet) escreve o resumo ou recado; outra chamada conta uma das acusações como fato. Leio todos os pares virados, sem olhar antes o que a regra disse, e tiro os que não viraram fato ou que o original já dá como fato.

### Critérios

1. Das viradas confirmadas na leitura, a regra aponta a frase em pelo menos **60%**.
2. Nos resumos certos, avisos sem razão em no máximo **3%** dos textos. Leio todos.
3. Fora os dois avisos novos, o relatório é **idêntico** ao da versão anterior em todos os pares.
4. Tempo do `compare`: no máximo **5%** a mais.
5. A suíte inteira passa.

Se o critério 1 ou o 2 reprovar, há uma segunda conferência com os trechos seguintes do mesmo sorteio, depois de corrigir a causa. Se reprovar de novo, a regra sai da versão.

## Primeira conferência: a regra das palavras reprovou

Das 197 acusações contadas como fato, a regra apontou **29**. O critério 1 pedia 60%. Nos 240 resumos certos, ela avisou em 5, todos sem razão (2,1%, dentro do critério 2). Fora os avisos novos, os 437 relatórios saíram idênticos.

A causa não se conserta com mais palavras. Quem se descuida quase nunca troca "acusado" por "culpado". O que some é "segundo o coletivo", "teria", "dizem que". Só que os resumos certos também perdem essas marcas: procurando a frase do original mais parecida, 31% deles têm uma frase assim, contra 37% dos errados.

Então perguntei o que o agente faz. Com 50 desses resumos errados e 30 certos, ele recebeu a página como está, com um lembrete geral, ou com a lista das frases que no original são suspeita ou acusação:

| | página como está | com o lembrete | com a lista |
|---|---|---|---|
| acusação devolvida ao que era | 43 de 50 | 44 de 50 | 46 de 50 |
| frases mudadas nos 30 certos | 121 | 112 | 118 |

O agente já conserta quase tudo sozinho. **Isso não é medida**, são poucos textos.

## O que muda, depois disso

- `accusation_settled` fica só para a troca que as palavras mostram: "acusado" que vira "culpado", "condenado" ou "bandido". Reprova quando o original não condena ninguém; quando condena alguém, é pergunta.
- `allegation_dropped` sai.
- Num pedido de corte, a página do `--plain` mostra até seis frases do original que são suspeita ou acusação e de que o texto fala, e pede ao agente que confira. No JSON, elas estão em `open_claims`. A lista não muda o resultado da comparação.

## Segunda conferência, congelada antes de escrever os textos

Os 240 trechos seguintes do mesmo sorteio (`--skip 240`), com resumo e virada como na primeira. Antes de abrir as respostas, leio cada virada ao lado do original e tiro as que não contam como fato o que era suspeita. Depois leio a frase correspondente de cada resposta, em ordem sorteada, sem saber de que página veio.

1. **Lista.** Das acusações que o agente deixa como fato com a página sem a lista, pelo menos **30%** a menos ficam com a lista. E a lista não deixa nenhuma a mais no total.
2. **Lista.** Nos 60 primeiros resumos certos que a têm, as frases mudadas crescem no máximo **5%**.
3. **Alerta.** Trocando por programa "acusado" por "culpado" ou "condenado" nos 240 trechos, ele vê pelo menos **80%**. Nos resumos certos, avisa sem razão em no máximo **1%**.
4. Fora o alerta e a lista, o relatório é **idêntico** ao da versão anterior em todos os pares.
5. Tempo do `compare`: no máximo **5%** a mais.
6. A suíte inteira passa.

Se o 1 ou o 2 reprovar, a lista sai. Se o 3 reprovar, o alerta sai. **Não há terceira.**

### Resultado da segunda conferência

Dos 200 resumos virados, tirei 45 antes de abrir qualquer resposta: 30 que não contam uma suspeita como fato, lidos ao lado do original, e 15 em que o modelo devolveu o mesmo texto. Um dos 155 que ficaram não tem a lista na página. Li às cegas as 242 frases que não eram iguais nem à virada nem à certa.

| critério | limite | medido |
|---|---|---|
| 1. acusações que o agente deixa como fato, em 154 | 30% a menos com a lista, e nenhuma a mais | **4** com a lista, **12** sem ela (67% a menos) |
| 2. frases mudadas em 60 resumos certos (436 frases) | até 5% a mais | **229** com a lista, 245 sem ela |
| 3. "acusado" trocado por "culpado" ou "condenado" | visto em 80% ou mais | **82 de 92** (89%); nenhum aviso em 240 resumos certos |
| 4. relatórios idênticos fora o alerta e a lista | todos | **440 de 440** |

Duas das quatro que ficaram com a lista só ficaram com ela (outras frases, as mesmas páginas): a leitura de um modelo varia de uma vez para outra. A lista também aparece em quase todo resumo de texto que fala de acusação (235 de 240 certos), porque mostra o que o original conta como suspeita, e não um erro.

### Tempo e suíte

| critério | limite | medido |
|---|---|---|
| 5. tempo do `compare` em 200 pares, contra a v0.81 | até 5% a mais | 0,6% a mais com corte pedido, 2,7% a menos sem corte |
| 6. suíte inteira | passa | passa |

**Os seis critérios passaram.**

## O que isso não prova

- As viradas são escritas por um modelo a pedido. As de uma pessoa descuidada podem ser outras.
- A regra lê palavras, não o processo: não sabe se a pessoa é culpada, só se o texto diz mais que o original.
- "Teria pago" que vira "pagou" já era apontado como mudança de tempo do verbo e não entra nesta conta.

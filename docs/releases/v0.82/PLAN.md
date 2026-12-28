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

## O que isso não prova

- As viradas são escritas por um modelo a pedido. As de uma pessoa descuidada podem ser outras.
- A regra lê palavras, não o processo: não sabe se a pessoa é culpada, só se o texto diz mais que o original.
- "Teria pago" que vira "pagou" já era apontado como mudança de tempo do verbo e não entra nesta conta.

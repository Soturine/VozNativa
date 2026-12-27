# Plano da v0.59: num corte pedido, perguntar só sobre o que ficou

Aberta em 27/12/2026, durante a conferência da v0.56, por ordem permanente do mantenedor. Este plano foi gravado antes de qualquer texto da conferência ser lido para esta rodada.

## O defeito

Quando alguém pede um resumo, o `compare` ainda conta palavras do original inteiro. "Cerca de: 4 antes, 3 agora" vira pergunta, e o "cerca de" saiu junto com a frase que o pedido mandou cortar. Em 2.768 resumos entregues por sessões reais, havia pergunta de quantidade, condição ou certeza em até 90% dos textos. Quatro de cada cinco eram de palavra que saiu, e não de palavra que entrou. A página que a Skill lê tinha sete pontos num resumo comum. Pergunta demais esconde a que importa.

## A mudança

1. **A palavra que saiu com a frase dela** não é mais pergunta. Continua sendo quando o texto ainda diz aquilo sem a palavra ("até 4 meses" → "4 meses").
2. **A palavra que veio de uma citação do original** também não é.
3. **O tamanho menor** não é pergunta: foi o pedido.
4. **Cumprimento, assinatura e título** ("Olá, pessoal", "Atenciosamente, [Seu nome]", "Resumo do texto") não são afirmação nova. A lista é fechada; "Olá, pessoal, o diretor saiu" continua sendo pergunta.
5. **As frases que ficaram de fora** vão para uma linha só da página, com as palavras delas.

Nada disso muda o que reprova, nem a comparação sem corte pedido. **O "não" que sai é sempre perguntado:** no desenvolvimento, a regra escondia 8 de cada 30 negações tiradas, e a negação saiu dela.

## Desenvolvimento

353 textos da primeira conferência da v0.56, já lidos naquela rodada.

| | antes | depois |
|---|---|---|
| pontos da página, metade dos textos | 7 | 4 |
| palavras da página, metade dos textos | 501 | 438 |
| texto que muda de resultado | — | 0 |
| palavra tirada pelo teste, que a versão anterior via | 959 | 936 (97,6%) |
| palavra posta pelo teste | 173 | 173 |
| afirmação posta no lugar do cumprimento | 343 | 343 |

Li 40 das perguntas que sumiram: todas eram de algo que o pedido mandou cortar.

## Conferência

Depois deste commit:

- `v059_what_stayed.py` nos textos entregues na segunda conferência da v0.56, que ainda está rodando. Leio 100 perguntas que sumiram.
- 100 sessões novas com a Skill desta versão, em tarefas daquela conferência, para saber se a página mais curta muda a resposta. Comparadas com as da v0.56 nas mesmas tarefas.

### Critérios

1. Pontos da página, na metade dos textos: **um terço** a menos, no mínimo.
2. Perguntas que sumiram e escondiam mudança de sentido: no máximo **2 de 100**.
3. Plantadas que a versão anterior via: a nova vê **95%** das palavras tiradas, **98%** das postas e **99%** das afirmações.
4. Texto que passa a reprovar ou deixa de reprovar: **zero**. Pergunta que só a nova faz: **zero**.
5. Tempo do `compare`: no máximo **5%** a mais.
6. Sessões: pelo menos **90%** das respostas contam que houve comparação ou o que conferir, no máximo **1%** negam, e os textos que reprovam não passam de **5 pontos** acima da v0.56.

Se um critério falhar, a parte sai ou tem uma segunda tentativa com textos novos.

## Resultado: passou

514 textos entregues na segunda conferência da v0.56, nunca lidos para esta regra, e 100 sessões novas.

| critério | limite | resultado |
|---|---|---|
| 1. pontos da página, metade dos textos | −1/3 | 6 → 4 |
| 2. perguntas que sumiram e escondiam mudança | 2 de 100 | 0 de 100 |
| 3. plantadas que a versão anterior via | 95%, 98%, 99% | tiradas, 1.543 de 1.572 (98%); postas, 329 de 329; afirmações, 499 de 499 |
| 4. texto que muda de resultado; pergunta só da nova | 0; 0 | 0; 0 |
| 5. tempo do `compare` | +5% | −17%, em tempo de processador |
| 6. respostas que contam a comparação; negam; reprovam | 90%; 1%; +5 pontos | 98 de 98; 0; 10 de 92 contra 14 de 91 |

O critério 5 ficou na linha na primeira medida, entre +0,6% e +5,3% com a máquina ocupada. Em vez de discutir o número, a leitura de palavras ficou mais rápida. Os relatórios de 2.768 textos saem idênticos com ela e sem ela.

## O que isso não prova

- Quem lê as perguntas é quem escreveu a regra.
- Resumo que esquece o principal não é erro para o `compare`. Ele mostra o que ficou de fora; quem pediu decide.

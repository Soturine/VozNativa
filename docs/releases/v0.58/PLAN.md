# Plano da v0.58: onde a frase acaba, e quem trocou de lado

Aberta em 27/12/2026, durante as conferências da v0.56 e da v0.57, por ordem permanente do mantenedor. Este plano foi gravado antes da coleta.

## Os defeitos

**A frase cortada (N24).** O ponto de uma inicial fechava a frase: "E. | coli", "D. | João", "O Estado de S. | Paulo", "Moura et al. | (2016)". Apareceu num texto acadêmico real. Quem corta errado mostra trecho pela metade, conta frase a mais e compara pedaços. Em 8.000 parágrafos da Wikipédia com inicial, 346 frases acabavam numa letra solta seguida de maiúscula.

**A troca de lado que não houve (N4).** O `compare` pergunta "as mesmas palavras trocaram de lado?" quando duas palavras cruzam uma terceira. Em 3.586 textos entregues por sessões reais, a pergunta apareceu em 1.361 (38%). Li 77: nenhuma troca. O resumo só pôs "no sábado" no começo ou juntou duas frases. Pergunta que nunca acerta ensina a pessoa a não ler as outras.

## A mudança

1. **A frase segue depois da inicial** quando o que vem antes é nome ("rei D.", "Moura, J.") e o que vem depois não é palavra de começo de frase. Depois de rótulo ela fecha: "vitamina C. A dose", "bloco B. Depois". "et al.", "c." e "m." seguem só antes de número.
2. **A pergunta da troca** fica como era quando a frase veio inteira (nove de cada dez palavras). Quando o texto resumiu, só valem as palavras coladas ao verbo ou a "antes"/"depois", cada uma dita uma vez. A citação que muda de lugar em volta de quem a disse não é troca.

## Desenvolvimento

| | antes | depois |
|---|---|---|
| frase que acaba em letra solta, 8.000 parágrafos da Wikipédia | 346 | 80 |
| o mesmo, em 60 artigos do SciELO | 68 | 26 |
| pontos de corte novos | — | 0 |
| pontos lidos que deviam continuar cortando | — | 1 de 180 |
| textos com a pergunta da troca (3.586) | 1.361 | 215 |
| textos que passam a reprovar, ou deixam de reprovar (7.621) | — | 0 |
| trocas plantadas que a versão anterior via | 460 | 435 |

## Conferência

Depois deste commit, `v058_sentences.py`:

- `collect`: 8.000 parágrafos com inicial, de uma parte da Wikipédia que nenhuma rodada leu para isto; e as páginas dos 40 artigos do SciELO coletados na v0.56, que só mediram PDF.
- `points`: sorteio de 75 pontos de cada fonte. Leio todos.
- `sides`: os textos entregues na segunda conferência da v0.56, que está rodando agora. Leio 100 perguntas que sumiram.

### Critérios

**A frase**

1. Pontos lidos que deviam fechar a frase: no máximo **3%** (4 de 150).
2. Pontos de corte novos: **zero**.
3. Frases que acabam em letra solta: **metade** ou menos.
4. Tempo do `diagnose`: no máximo **5%** a mais.

**A troca**

5. Textos com a pergunta: no máximo **um quarto** dos que tinham.
6. Trocas verdadeiras entre as 100 perguntas que sumiram: no máximo **1**.
7. Trocas plantadas que a versão anterior via: a nova vê pelo menos **98%** numa cópia do original e **80%** num resumo.
8. Texto que passa a reprovar ou deixa de reprovar: **zero**.
9. Tempo do `compare`: no máximo **5%** a mais.

As duas partes são julgadas em separado. A que falhar sai, ou tem uma segunda tentativa com textos novos.

## Primeira leitura dos pontos: na linha, e por isso refeita

10.597 parágrafos, 4.748 pontos que deixaram de fechar a frase, nenhum corte novo. As frases que acabam em letra solta caíram de 5.585 para 981. O SciELO só deu 44 pontos, então li 119.

Três deviam fechar a frase: "na época de Jaime I. Relatórios de 1657", "Apêndice L. Página 996" e um "A. Q.E.D." de lógica. Um quarto é duvidoso ("orbital d. passando a ter"). Com três são 2,5%; com quatro, 3,4%, e o limite é 3%. Para não decidir por interpretação, corrigi as causas e a parte vai a uma segunda leitura: 150 pontos de outras páginas da Wikipédia (`collect --second`), com os critérios 1 a 3 iguais, neste commit.

## Segunda leitura dos pontos: passou

8.000 parágrafos de outras páginas, 5.793 pontos que deixaram de fechar a frase.

| critério | limite | resultado |
|---|---|---|
| 1. pontos lidos que deviam fechar | 3% | 1 de 150 (0,7%) |
| 2. cortes novos | 0 | 0 |
| 3. frases que acabam em letra solta | metade | 7.068 → 1.459 (um quinto) |
| 4. tempo do `diagnose` | +5% | −1%, dentro do ruído |

Depois da leitura, um teste mostrou que rótulo com maiúscula ("Apêndice L. Página 9") ainda passava por nome. O conserto mudou 4 dos 5.793 pontos, e os quatro eram rótulos: "Série A. Contou", "Série B. Termina", "Grupo B. Alcançou", "Classe A. Posteriormente".

## A troca de lado: passou

514 textos entregues na segunda conferência da v0.56, nunca lidos para esta regra.

| critério | limite | resultado |
|---|---|---|
| 5. textos com a pergunta | um quarto | 191 → 22 (um oitavo) |
| 6. trocas verdadeiras entre 100 perguntas que sumiram | 1 | 0 |
| 7. trocas plantadas que a versão anterior via | 98% na cópia, 80% no resumo | 20 de 20; 29 de 31 |
| 8. texto que muda de resultado | 0 | 0 |
| 9. tempo do `compare` | +5% | +1%, em tempo de processador |

São poucas trocas plantadas nestes textos: 51. No desenvolvimento eram 460, e a versão nova via 435.

## O que isso não prova

- Quem lê os pontos e as perguntas é quem escreveu a regra.
- Troca que o resumo faz longe do verbo não é mais perguntada aqui. A leitura das 77 e o critério 6 dizem com que frequência isso acontece, não que nunca aconteça.

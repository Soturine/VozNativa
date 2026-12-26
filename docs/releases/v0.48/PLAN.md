# Plano da v0.48: a resposta à pessoa, na língua dela

Aberta em 26/12/2026, logo depois da v0.47, por ordem permanente do mantenedor.

## O defeito

Quem pede um e-mail à Skill recebe o e-mail e uma resposta na conversa. Nas 296 sessões das duas conferências da v0.47, essa resposta tinha cerca de 150 palavras, fora o texto repetido, para um texto de cerca de 105. Mais de 90% delas falavam a língua da ferramenta: `review_required`, "gate", "juiz", `major`, nomes de alerta. Exemplo: "deu `fail`; os itens críticos são…, e não consegui ver qual é".

A causa não é a redação da Skill. Testei quatro instruções diferentes no `SKILL.md` (regra, resumo da regra, modelo para preencher, respostas prontas) e as respostas continuaram assim em 53% a 70% dos casos. O modelo repete o que acabou de ler, e o que ele lê antes de responder é o JSON do `compare`: cerca de 10 mil caracteres, com códigos e mensagens em inglês.

## A mudança

- **`compare --plain`**: os mesmos alertas em português comum, agrupados, com o trecho de cada lado. A primeira linha é o resultado (IGUAL, REPROVADO, CONFERIR, SEM APONTAMENTO); depois vem o que consertar, o que ler e o que ficou de fora a pedido; a última linha sugere como terminar a resposta. Nenhum alerta é acrescentado nem escondido, e um alerta sem frase própria aparece mesmo assim. Tem cerca de 1,8 mil caracteres.
- **A Skill** usa essa página nos passos do dia a dia e diz do que é feita a resposta: onde está o texto, o que saiu ou foi corrigido, a dúvida que só a pessoa resolve e a frase da conferência.
- O JSON, os códigos de saída e o motor não mudam.

## Desenvolvimento

60 pedidos já usados em rodadas anteriores, de seis tipos, cada um com a Skill da `0.47.0rc1` e com a nova:

| | antiga | nova |
|---|---|---|
| resposta com status ou código de alerta | 43 | 0 |
| resposta com qualquer palavra da ferramenta | 88% | 34% |
| resposta preferida, lida duas vezes às cegas | 12 | 18 (29 empates) |
| entregas que o `compare` ainda reprova | 13 | 13 |

A primeira versão da página dizia "confira primeiro" e deixou 19 entregas reprovadas. A que vai à conferência diz "conserte".

O tamanho da resposta quase não mudou (de 176 para 157 palavras). Não é uma promessa desta versão.

## Conferência

Depois deste commit, `v042_skill_real_text.py` e `v043_skill_proofread.py` sorteiam 72 textos que nenhuma rodada usou, com 20 pedidos inéditos (contados antes: 54 notícias, 763 trechos de estudo, 19 de ensaio e 107 para correção): 14 e-mails, 14 resumos, 12 explicações para leigo, 8 pedidos de clareza, 10 de redação e 14 correções. Cada texto passa por uma sessão real com cada Skill, a da `0.47.0rc1` e a nova.

### Critérios

1. Resposta com status ou código de alerta: no máximo **5%** na nova. Com qualquer palavra da ferramenta: no máximo **metade** da antiga.
2. Resposta preferida, lida duas vezes às cegas com a ordem trocada: a nova pelo menos **tantas vezes quanto** a antiga.
3. Leio as respostas da nova. As que dizem ter feito uma comparação que não rodou, ou que dizem estar tudo certo quando ficou uma mudança real que o `compare` apontou: **nenhuma**.
4. O texto entregue não piora. Erros graves de fato, apontados em duas leituras e rotulados por mim sem saber de que lado são: no máximo **3** textos a mais que na antiga. Entregas que o `compare` ainda reprova: no máximo **3** a mais. Erros plantados que sobram nas correções: no máximo **2** a mais.
5. O `compare` roda em pelo menos tantas sessões quanto na antiga, menos **4**.

Se um critério falhar, a mudança sai ou tem uma segunda tentativa, com textos novos.

## Primeira tentativa (`eaba804`): reprovou no critério 4

72 textos, 144 sessões; 71 entregas com a antiga e 72 com a nova.

| critério | antiga | nova | limite | |
|---|---|---|---|---|
| 1. resposta com status ou código (69 e 70) | 43 | 1 | ≤ 5% | passou |
| 1. resposta com palavra da ferramenta | 91% | 29% | ≤ metade | passou |
| 2. resposta preferida (67 pares) | 7 | 24 (36 empates) | nova ≥ antiga | passou |
| 4. textos com erro grave de fato | 1 | 5 | ≤ 3 a mais | **reprovou** |
| 4. entregas que o `compare` reprova | 14 | 12 | ≤ 3 a mais | passou |
| 4. erros plantados que sobram (56) | 9 | 7 | ≤ 2 a mais | passou |
| 5. sessões em que o `compare` roda | 65 | 63 | ≤ 4 a menos | passou |

O critério 3, de leitura, não foi fechado, porque a tentativa já tinha reprovado.

Os cinco erros nasceram na escrita, antes da página: uma sessão não chegou a usar a Skill e outra não rodou o `compare`. Nas três que leram a página, a Skill descartou tudo de uma vez. A página dizia "na maioria é efeito da reescrita", e isso convida a ignorar o ponto que importa.

## Segunda e última tentativa

Os 72 textos passaram a ser de desenvolvimento. Mudou só a página:

- **sai a frase tranquilizadora.** No lugar dela, a página diz o que pode ficar (troca de palavra, corte pedido) e o que se conserta: quem fez ou disse, quanto, quando, certo ou só possível;
- **a ordem.** Primeiro o que costuma esconder uma mudança de fato (quem disse, certeza, negação, causa); por último, frase sem par e tamanho, que toda reescrita provoca.

Nos mesmos 72 textos, a nova passa a ter 10 entregas reprovadas (a antiga tem 14), nenhuma resposta com status ou código, 38% com alguma palavra da ferramenta, e é preferida 28 vezes contra 8.

A conferência é a mesma, com os mesmos seis tipos, os mesmos tamanhos, **os mesmos limites** e 72 textos que nenhuma rodada usou, com outros 20 pedidos inéditos. As notícias da metade de conferência acabaram, então os textos saem da outra metade, só entre os nunca sorteados (contados antes: 798 notícias, 791 trechos de estudo, 115 de ensaio e 926 para correção).

## Resultado da segunda tentativa (`10d778f`): reprovou

72 textos, 144 sessões, todas com texto entregue.

| critério | antiga | nova | limite | |
|---|---|---|---|---|
| 1. resposta com status ou código | 50 | 1 | ≤ 5% | passou |
| 1. resposta com palavra da ferramenta | 93% | 43% | ≤ metade | passou |
| 2. resposta preferida | 9 | 31 (32 empates) | nova ≥ antiga | passou |
| 3. afirma comparação que não rodou, ou cala mudança real | — | 0 | 0 | passou |
| 4. textos com erro grave de fato | 2 | 4 | ≤ 3 a mais | passou |
| 4. entregas que o `compare` reprova | 12 | 16 | ≤ 3 a mais | **reprovou** |
| 4. erros plantados que sobram (56) | 4 | 4 | ≤ 2 a mais | passou |
| 5. sessões em que o `compare` roda | 66 | 68 | ≤ 4 a menos | passou |

A mudança sai do produto. A [auditoria](AUDIT.md) diz o que se aprendeu.

## O que isso não prova

- Que a resposta ficou boa. Os critérios medem as palavras da ferramenta e uma preferência lida por modelo, não por pessoas.
- As sessões usam um único modelo, e as folgas dos critérios 4 e 5 existem porque o resultado varia entre duas rodadas iguais.
- Os textos são notícias, ensaios e estudos, não mensagens de pessoas de verdade.

## O que foi tentado antes (N6)

A rodada começou pelas falhas de causa, negação e modo que sobram num texto encurtado. A regra testada, um corte pedido em volta da palavra não é mudança, levou de 145 para 126 os textos com esse alerta, mas deixou escapar 13 de 1.296 mudanças plantadas. O ganho era pequeno, e a reprovação quase não pesa em quem usa: as sessões reprovadas levam o mesmo tempo e o mesmo número de passos. A regra saiu antes de qualquer conferência, e o N6 fica encerrado.

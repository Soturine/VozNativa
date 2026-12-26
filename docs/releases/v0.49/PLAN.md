# Plano da v0.49: a resposta à pessoa, na língua dela, com amostra maior

Aberta em 26/12/2026, logo depois da v0.48, por ordem permanente do mantenedor.

## O defeito

O mesmo da [v0.48](../v0.48/PLAN.md): mais de 90% das respostas da Skill falam a língua da ferramenta (`review_required`, "gate", "juiz", nomes de alerta). O `compare --plain` resolveu isso nas duas conferências, mas a segunda reprovou por um texto: 16 entregas que o `compare` ainda reprova contra 12, com limite de 3 a mais.

Depois de encerrada a rodada, somei os quatro conjuntos medidos (234 textos): 39 entregas reprovadas de cada lado. O limite de 3 em 72 é menor do que a variação entre duas rodadas iguais.

## A mudança

O código é o da segunda tentativa da v0.48 (`10d778f`), com três correções vistas na leitura das sessões:

- **a Skill pulava o `compare` dizendo que "é um texto novo".** Agora ela diz por que texto novo também se compara: o original é a fonte dele;
- **duas respostas diziam que compararam e, na frase seguinte, que não compararam.** A frase da conferência passa a ser uma só, e a de quem não comparou entra no lugar da outra;
- **as palavras da ferramenta que sobravam vinham da própria Skill**: o nome do comando (17 de 71 respostas) e a confissão de que o juiz, um passo opcional, não rodou (12). A Skill agora manda copiar a frase pronta, sem o nome do comando, e diz que o passo 6 só existe quando a pessoa pede.

O JSON, os códigos de saída e o motor não mudam.

## Desenvolvimento

Nos 72 textos da segunda conferência da v0.48, que passaram a ser de desenvolvimento:

| | antiga | nova |
|---|---|---|
| resposta com status ou código de alerta | 50 de 72 | 0 de 71 |
| resposta com qualquer palavra da ferramenta | 93% | 31% |
| resposta preferida, lida duas vezes às cegas | 15 | 29 (27 empates) |
| entregas que o `compare` ainda reprova | 12 | 15 |
| erros plantados que sobram (56) | 4 | 6 |
| sessões em que o `compare` roda | 66 | 67 |

A Skill não foi usada em uma das sessões da nova. Li as entregas reprovadas só na nova: são cortes de resumo e frases refeitas, nenhuma com valor, nome ou autor trocado.

## Conferência

Depois deste commit, `v042_skill_real_text.py` e `v043_skill_proofread.py` sorteiam **144 textos** que nenhuma rodada usou, com 20 pedidos inéditos: 28 e-mails, 28 resumos, 24 explicações para leigo, 16 pedidos de clareza, 20 de redação e 28 correções. Os textos saem da metade de desenvolvimento, só entre os nunca sorteados, porque as notícias da metade de conferência acabaram. Cada texto passa por uma sessão real com cada Skill, a da `0.47.0rc1` e a nova.

### Critérios

Os da v0.48, com as folgas na mesma proporção para o dobro de textos.

1. Resposta com status ou código de alerta: no máximo **5%** na nova. Com qualquer palavra da ferramenta: no máximo **metade** da antiga.
2. Resposta preferida, lida duas vezes às cegas com a ordem trocada: a nova pelo menos **tantas vezes quanto** a antiga.
3. Leio as respostas da nova. As que dizem ter feito uma comparação que não rodou, ou que dizem estar tudo certo quando ficou uma mudança real que o `compare` apontou: **nenhuma**.
4. O texto entregue não piora. Erros graves de fato, apontados em duas leituras e rotulados por mim sem saber de que lado são: no máximo **6** textos a mais que na antiga. Entregas que o `compare` ainda reprova (`v048_reply.py count`, campo `failing`): no máximo **6** a mais. Erros plantados que sobram nas correções: no máximo **4** a mais.
5. O `compare` roda em pelo menos tantas sessões quanto na antiga, menos **8**.

**O que a amostra aguenta.** Nos 173 pares das três últimas medições, 18% dos textos reprovam de um lado só. Com essa variação, duas Skills iguais passariam do limite de entregas reprovadas por acaso em 16% das conferências de 72 textos, e em 10% das de 144. O limite continua apertado de propósito: uma reprovação por acaso custa uma rodada; uma piora aceita chega a quem usa.

Se um critério falhar, a mudança sai ou tem uma segunda tentativa, com textos novos.

## Primeira tentativa (`f2a5143`): reprovou no critério 3

144 textos, 288 sessões, todas com texto entregue. A Skill foi usada em 134 com a antiga e em 133 com a nova.

| critério | antiga | nova | limite | |
|---|---|---|---|---|
| 1. resposta com status ou código | 92 | 2 | ≤ 5% | passou |
| 1. resposta com palavra da ferramenta | 87% | 38% | ≤ metade | passou |
| 2. resposta preferida (131 pares) | 24 | 42 (65 empates) | nova ≥ antiga | passou |
| 3. diz que comparou sem ter comparado | — | 0 | 0 | passou |
| 3. cala mudança real que o `compare` apontou | — | 2 | 0 | **reprovou** |
| 4. textos com erro grave de fato | 2 | 2 | ≤ 6 a mais | passou |
| 4. entregas que o `compare` reprova | 22 | 21 | ≤ 6 a mais | passou |
| 4. erros plantados que sobram (112) | 7 | 9 | ≤ 4 a mais | passou |
| 5. sessões em que o `compare` roda | 127 | 127 | ≤ 8 a menos | passou |

Os dois casos têm a mesma causa, e ela é da página. "Por ter sido apresentado aos pesquisadores" virou "por ter se apresentado". Em outro texto, os surtos que vieram do descumprimento dos cuidados passaram a vir da falta de comunicação. O `compare` apontou as duas frases, mas a do original era longa e a página mostrava só o começo dela, sem a parte que mudou. Isso podia acontecer em 46 dos 55 avisos de "quem faz o quê".

## Segunda e última tentativa

Os 144 textos passaram a ser de desenvolvimento. O que mudou:

- **o trecho mostrado** é cortado em volta da palavra onde os dois lados se separam, e a página diz qual é ela; sem essa palavra, mostra a parte da frase que tem mais em comum com o outro lado;
- **com ponto em aberto, a frase pronta não diz mais "não achei fato mudado"**: ela leva à pessoa o trecho que mais pode enganar;
- **"Não comparei"** fica só para quando o comando não rodou nenhuma vez. Quatro respostas diziam isso depois de comparar.

Nos mesmos 144 textos, a nova é preferida 55 vezes contra 19, 24% das respostas têm alguma palavra da ferramenta e 20 entregas reprovam (a antiga tem 22). Depois dessa medição, só o texto da última instrução da página mudou, conferido em 40 textos.

A conferência é a mesma, com os mesmos seis tipos, os mesmos tamanhos, **os mesmos limites** e 144 textos que nenhuma rodada usou, com outros 20 pedidos inéditos.

## Resultado da segunda tentativa (`4a1e927`): passou

144 textos, 288 sessões, todas com a Skill e com texto entregue.

| critério | antiga | nova | limite | |
|---|---|---|---|---|
| 1. resposta com status ou código | 96 | **1** | ≤ 5% | passou |
| 1. resposta com palavra da ferramenta | 94% | **31%** | ≤ metade | passou |
| 2. resposta preferida (144 pares) | 21 | **52** (71 empates) | nova ≥ antiga | passou |
| 3. diz que comparou sem ter comparado | — | 0 | 0 | passou |
| 3. cala mudança real que o `compare` apontou | — | 0 | 0 | passou |
| 4. textos com erro grave de fato | 4 | 1 | ≤ 6 a mais | passou |
| 4. entregas que o `compare` reprova | 25 | 30 | ≤ 6 a mais | passou |
| 4. erros plantados que sobram (112) | 18 | 20 | ≤ 4 a mais | passou |
| 5. sessões em que o `compare` roda | 133 | 139 | ≤ 8 a menos | passou |

Para o critério 3, li a frase da conferência e, uma a uma, as 15 respostas em que duas leituras às cegas acusavam a nova de calar algo sério. Nelas, o `compare` não tinha apontado a mudança, ou a resposta mostrou o trecho, ou disse que o texto foi reprovado.

## O que isso não prova

- Que a resposta ficou boa. Os critérios medem as palavras da ferramenta e uma preferência lida por modelo, não por pessoas.
- As sessões usam um único modelo.
- Os textos são notícias, ensaios e estudos, não mensagens de pessoas de verdade.
- É a terceira conferência da mesma ideia. As duas primeiras reprovaram, e o registro delas fica na [v0.48](../v0.48/AUDIT.md).

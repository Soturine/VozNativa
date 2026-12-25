# Auditoria da v0.27

O mantenedor abriu a rodada em 24/12/2026 ("pode abrir a v0.27 começando pelas citações que atravessam parágrafos"). O [plano](PLAN.md) e os dois adendos ([PLAN_2](PLAN_2.md), [PLAN_3](PLAN_3.md)) foram escritos antes da medida que cada um governa. A evidência bruta fica fora do repositório, em `../v012-integral-evidence/v027-*`, com selo de hashes.

## Resumo

A rodada tinha dois alvos. **Um entrou, o outro foi reprovado e ficou fora.**

| Citação | Resultado |
|---|---|
| abre com um sinal e fecha com outro (“assim") | **entra** (T3a) |
| aspas retas dentro de aspas retas ("um "caso" assim") | **entra** (T3a) |
| atravessa parágrafos | **fica fora** (T3b): em 1 de 3 aspas esquecidas, juntou narração e fala |

O código que sai na versão, medido em 315 textos nunca lidos antes:

| Medida | Antes | Depois |
|---|---|---|
| citação de sinais misturados protegida inteira | 0 de 90 | 90 de 90 |
| nela, palavra apagada apontada como mudança de citação | 17 de 87 | 87 de 87 |
| nela, palavra trocada | 17 de 87 | 87 de 87 |
| nela, acento tirado | 14 de 81 | 81 de 81 |
| nela, vírgula tirada | 8 de 45 | 45 de 45 |
| nela, aspas tiradas | 21 de 90 | 90 de 90 |
| nela, palavra dobrada: o PROOFREAD altera a citação | 65 de 87 | 0 de 87 |
| alerta de citação ao editar só a prosa seguinte | 11 de 43 | 0 de 43 |
| reta dentro de reta protegida inteira | 0 de 17 | 17 de 17 |

## O defeito

O código só formava par com sinais do mesmo desenho. Notícia mistura os sinais com frequência, e a fala que abre com “ e fecha com " não era valor protegido: o PROOFREAD a corrigia, e o `compare` quase nunca apontava uma palavra trocada nela. Os sinais que sobravam ainda formavam par com os da fala seguinte, e a **narração** entre as duas ficava protegida no lugar delas.

## A correção (`d4e36f8`, `56f2996`)

- Quando os sinais de um parágrafo não formam par pelo desenho, cada um é lido pela posição: abre ou fecha.
- Os sinais empilham, retos ou não, e vale o par de fora.
- Uma aspa esquecida sobra aberta e não protege nada. Se a prosa dentro do par diz quem falou ("..., disse o chefe"), o par também não vale.
- Parágrafo com os sinais em ordem segue o caminho antigo, sem mudança.

## Três tentativas

| Tentativa | O que aconteceu |
|---|---|
| 1 e 2 | a conferência reprovou os critérios 5 e 7: a aspa reta interna tomava o lugar da externa, e duas citações legítimas perderam proteção (`mq-0044`, `mq-0050`) |
| 3 | autorizada pelo mantenedor, com plano novo, dois critérios a mais e conjuntos novos; é a que está na versão |

O caso da reprovação já tinha aparecido no desenvolvimento e foi subestimado. Por isso a terceira tentativa passou a rodar o PROOFREAD em toda citação dos textos cuja leitura mudou: 1.049 citações em 214 textos.

## Conferência da terceira tentativa

Uma vez por conjunto, código congelado `9a81369` contra `56f2996`, com as citações quebradas lidas e rotuladas antes ([LABELS.json](../../../evals/v027/LABELS.json)).

| Conjunto novo | Textos | Papel |
|---|---|---|
| `news-sixteenth` | 120 notícias | sorteio |
| `science-2023b` | 120 artigos | sorteio |
| `mixed-quotes-2` | 60 notícias | dirigido: sinais misturados |
| `nested-quotes` | 15 notícias | dirigido: reta dentro de reta |
| `cross-quotes` | 54 textos | dirigido: entre parágrafos |

| Critério | Resultado |
|---|---|
| 1. misturadas, 95% por tipo | cumprido: todos os casos |
| 2. entre parágrafos, 80% por tipo | cumprido: de 86% a 96% |
| 3. aspa esquecida, no máximo uma junção falsa em dez | **não cumprido: 1 de 3** (`xo-0009`) |
| 4. controles | misturadas e aninhadas: nenhum alerta. Entre parágrafos, unir os parágrafos ainda gera alerta em 9 de 52 (antes 52) |
| 5. citações comuns | nenhuma citação legítima perdeu alerta |
| 6. R9 | 1.842 linhas, nenhuma perdida |
| 7. ganhos da v0.25 | nenhuma citação alterada em 181 |
| 8. reta dentro de reta | todos os casos; são 17, abaixo dos 20 do critério, então valem como número publicado |
| 9. PROOFREAD dentro das quebradas | misturadas e aninhadas: nenhuma alterada em 104. Entre parágrafos: 6 de 52 |

O plano dizia o que fazer se só o 2 ou o 3 falhasse: sai a T3b. Os alertas do critério 4 e as alterações do 9 também são todos dela. Ela foi retirada em `8ee2619`, sem nenhum outro ajuste, e o código que restou foi medido de novo nos cinco conjuntos. É dele a tabela do resumo. No `cross-quotes`, ele dá o mesmo resultado que o código congelado.

### Diferenças lidas uma a uma

| Texto | O que é | Conta como queda? |
|---|---|---|
| `n16-0055`, `mr-0041` | narração entre duas falas, que o código antigo protegia | não |
| `n16-0098` | o controle tirou uma palavra de dentro de uma citação misturada, agora apontada | não |
| `nq-0001` | o instrumento testa a crase na frase recortada, sem a aspa que fecha; no texto inteiro o erro continua só sugerido | não |

### Por que a T3b falhou

`“A Petrobras continuará adotando medidas (...) mencionou a nota.` Faltou fechar as aspas, e a atribuição vem sem vírgula antes. O código não a reconheceu e juntou o parágrafo à fala seguinte. No desenvolvimento, 2 de 7 aspas esquecidas já tinham sido juntadas.

## Também nesta versão

- [Página do projeto](https://soturine.github.io/VozNativa/), com exemplos que o próprio verificador calculou (`scripts/build_site_demo.py`), e README reescrito. Entraram na `main` antes, pela PR #31.

## Registrado, sem correção

| Padrão | Nota |
|---|---|
| citação que atravessa parágrafos | nenhuma protegida; a tentativa protegia 45 de 52, e o que falta é reconhecer a aspa esquecida |
| um sinal solto entre espaços (`defeituosa " levaram`) | não dá para dizer se abre ou fecha, e o parágrafo inteiro segue o caminho antigo (`mq-0013`) |
| frase colada sem a aspa que fecha | o trecho não é lido como citação e pode ser corrigido |
| trecho estrangeiro no meio de uma frase em português, sem aspas | herdado da v0.25 |

## O que esta rodada não prova

Nenhum conjunto daqui é o holdout independente: o projeto escreveu as regras de todos. Os dirigidos dizem se a regra funciona, e não com que frequência o caso ocorre; no sorteio, 5 de 120 notícias e 1 de 120 artigos tinham sinais misturados. As mudanças foram postas por um script, não por um modelo reescrevendo. Quem leu e rotulou as citações foi o agente que escreveu o código. Não houve revisão humana. A 1.0 continua dependendo de H1 e H2, com o [pacote da v0.24](../v0.24/HUMAN_REVIEW.md) pronto para envio.

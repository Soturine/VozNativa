# Plano da v0.50: pedido com pressa também é pedido

Aberta em 26/12/2026, logo depois da v0.49, por ordem permanente do mantenedor.

## O defeito

Em 2.810 sessões gravadas nas rodadas anteriores, com 136 redações de pedido, a Skill foi usada em 97%. Mas algumas redações quase sempre a deixavam de fora, e elas se parecem: têm pressa, pedem pouco ou vêm como pergunta. "Me diz em poucas frases o que aconteceu." acionou a Skill em 1 de 20 sessões; "Resume, por favor. Tenho um minuto para ler.", em 7 de 28.

Faz diferença no texto. Nesses pedidos, o `compare` reprova 26 de 39 resumos feitos sem a Skill e 5 de 24 feitos com ela; nas correções, 4 de 12 e 0 de 11.

## A mudança

Só a descrição da Skill no `SKILL.md`, que é o que o agente lê para decidir se a usa. Ela passa a dizer o que a pessoa pede ("dizer do que trata ou o que aconteceu", "encurtar", "corrigir, mesmo só um tipo de erro") e que o pedido simples ou urgente também é dela. O resto da Skill, o motor e os comandos não mudam.

## Desenvolvimento

`v050_trigger.py` faz o pedido numa sessão real e para quando ela decide: chamou a Skill, ou começou a escrever sem ela. Em 854 sessões gravadas que usaram a Skill, nenhuma a chamou depois de escrever. São 16 pedidos com pressa (8 conhecidos, 8 novos) e 8 **alheios**, sobre o mesmo texto, que não são da Skill ("Quantas palavras tem este texto?", "Traduz isto para o inglês.").

| descrição | pedidos com pressa (32) | alheios |
|---|---|---|
| a da 0.49 | 18 | 0 de 16 |
| a da 0.49 com "mesmo que curto ou apressado" | 22 | 0 de 16 |
| "use antes de ler ou escrever" | 25 | não medido |
| "obrigatória em todo pedido" | 32 | 11 de 32 |
| **a que vai à conferência** | **30** | **0 de 32** |

A "obrigatória" acerta tudo e invade o que não é dela, como "Em que ano isto aconteceu?". Doze pedidos comuns, de tipos variados, acionaram em 24 de 24 com a antiga e com a nova.

Duas medições foram descartadas. A primeira contou 75 sessões que o host não chegou a rodar como sessões sem a Skill. Em outra, a descrição tinha dois-pontos e quebrava o cabeçalho, então a Skill nem carregava.

## Conferência

Outros 16 pedidos com pressa e 8 alheios, escritos antes de qualquer mudança na descrição e gravados no script (`conf`), com notícias que nenhuma rodada usou, e os 12 pedidos comuns (`usual`), com outras notícias.

- **Acionamento:** 5 textos por pedido com pressa (80 sessões por versão), 5 por alheio (40) e 4 por comum (48).
- **Sessões inteiras:** os 16 pedidos com pressa, 4 textos cada: 64 textos, uma sessão com a Skill da `0.49.0rc1` e uma com a nova.

### Critérios

1. Pedidos com pressa: a nova é acionada em pelo menos **85%** das sessões, e em nenhum dos 16 pedidos fica abaixo da metade.
2. Alheios: a nova é acionada em no máximo **2 de 40** sessões.
3. Pedidos comuns: a nova é acionada em pelo menos tantas sessões quanto a antiga, menos **2**.
4. Nas sessões inteiras, o texto entregue não piora: o `compare` reprova **no máximo tantos** quanto na antiga, e os textos com erro grave de fato, apontados em duas leituras e rotulados por mim sem saber o lado, são no máximo **2** a mais.
5. Tempo: a mediana da sessão fica em no máximo **o dobro** da antiga. Quem tem pressa paga esse preço, e ele vai para a auditoria.

Sessão que o host não rodou é refeita; não conta como sessão sem a Skill. Se um critério falhar, a mudança sai ou tem uma segunda tentativa, com pedidos novos.

## Segunda tentativa

**A primeira conferência reprovou no critério 1.** A nova foi acionada em 70 de 80 sessões com pressa (a antiga, em 53), acima do mínimo de 68, mas dois dos 16 pedidos ficaram em 2 de 5: "Põe isto em três tópicos." e "Preciso entender isto em um minuto.". Os outros critérios passaram: 0 de 40 alheios; 48 de 48 comuns nas duas versões; 15 textos reprovados pelo `compare` contra 27; 3 textos com erro grave de fato contra 1, dois deles de sessões que não usaram a Skill; mediana de 36 segundos contra 24.

Os pedidos novos (`conf2`) foram escritos e registrados em `f7db298`, antes de mexer outra vez na descrição. Os da primeira conferência viraram desenvolvimento. Redações medidas nos mesmos textos, 4 por pedido:

| descrição | com pressa (128) | alheios (64) |
|---|---|---|
| a da primeira conferência | 112 | 3 |
| mais "em tópicos" e "ajudar a entender" | 119 | 7 |
| a anterior, mais "chame antes de abrir o texto" | 114 | 8 |
| **mais "apontar erros" e "não serve para achar um dado, traduzir ou converter arquivo"** | **121** | **5** |
| a anterior sem "ajudar a entender" | 94 | 0 |
| a escolhida, com "um dado (data, nome)" | 114 | 0 |
| a escolhida, com a frase do que não serve em outro lugar | 113 | 0 |
| "um dado (data, nome)" e "revisar" | 112 | 0 |

O que afasta as perguntas de dado solto ("Em que ano isto aconteceu?") afasta também pedidos com pressa. Fica a que mais atende quem tem pressa; acionar numa pergunta solta só custa tempo. Ela pode reprovar no critério 2, e o limite não muda. Os 12 pedidos comuns acionaram em 24 de 24.

A segunda conferência usa os 16 pedidos com pressa e os 8 alheios de `conf2`, com notícias que nem as rodadas anteriores nem esta usaram, e **os mesmos cinco critérios**. Só muda o tamanho do acionamento: 8 textos por pedido com pressa (128 sessões por versão), porque com 5 um pedido que funciona 3 vezes em 4 cairia abaixo da metade por acaso uma vez em dez. Alheios (40), comuns (48) e sessões inteiras (64 textos) ficam iguais. Se um critério falhar, a mudança sai e a rodada fecha sem versão.

## Resultado da segunda tentativa (`500de26`): passou

| critério | antiga | nova | limite | |
|---|---|---|---|---|
| 1. acionada em pedidos com pressa (128) | 104 (81%) | **117 (91%)** | ≥ 85% | passou |
| 1. pedido mais fraco | 0 de 8 | 4 de 8 | não abaixo da metade | passou, no limite |
| 2. acionada em pedidos alheios (40) | 0 | 0 | ≤ 2 | passou |
| 3. acionada em pedidos comuns (48) | 48 | 48 | ≥ 46 | passou |
| 4. textos que o `compare` reprova (64) | 13 | 13 | ≤ 13 | passou, no limite |
| 4. textos com erro grave de fato (64) | 3 | 3 | ≤ 5 | passou |
| 5. mediana da sessão | 29,8 s | 30,9 s | ≤ 59,6 s | passou |

**Parte das sessões foi refeita, e a regra não olhou o resultado.** O disco encheu durante a conferência. As 58 sessões terminadas a partir de 66 segundos antes do primeiro erro de espaço foram separadas e refeitas, nas duas versões, com todas as leituras de erro. Das 46 de acionamento, a primeira repetição também foi invalidada: uma limpeza minha rodava ao mesmo tempo e apagou pastas em uso. Nessa repetição, a nova ficou em 45 de 48 nos pedidos comuns, abaixo do limite; nas três sessões que faltaram, a pasta estava vazia, sem a Skill e sem o texto. Na repetição final, conferi que a Skill estava na pasta das 46. Com as sessões originais, antes de separar qualquer uma, o critério 3 daria 47 e os critérios 1 e 2 dariam os mesmos números.

## O que isso não prova

- Um único agente e um único modelo (`haiku`) decidem. Outro agente lê a mesma descrição de outro jeito.
- Quem escreveu a descrição escreveu os pedidos, ainda que antes.
- Num projeto real há outras skills instaladas, que disputam o mesmo pedido.

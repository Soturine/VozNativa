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

## O que isso não prova

- Um único agente e um único modelo (`haiku`) decidem. Outro agente lê a mesma descrição de outro jeito.
- Quem escreveu a descrição escreveu os pedidos, ainda que antes.
- Num projeto real há outras skills instaladas, que disputam o mesmo pedido.

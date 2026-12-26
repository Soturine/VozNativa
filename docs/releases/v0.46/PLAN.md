# Plano da v0.46: um corte pedido não é uma falha

Aberta em 26/12/2026, logo depois da v0.45, por ordem permanente do mantenedor. O defeito apareceu em uso real, nas sessões da [v0.43](../v0.43/AUDIT.md): alguém pede um texto mais curto, a Skill entrega um texto curto e certo, e o `compare` reprova. Num dos casos a Skill entregou a mensagem certa e avisou a pessoa de que o verificador tinha reprovado. Eram 22 falhas por causa de dois valores novos, "12" e "28 de maio de 2021".

## As duas causas

1. **O relatório diz "não está na fonte" quando está.** Uma citação conta como um bloco só, e os valores dentro dela não eram vistos. Quem conta com as próprias palavras o que a fonte põe entre aspas era acusado de inventar o número. Dois erros menores levam ao mesmo lugar: "14.308.215." no fim da frase era lido como versão de programa, e "Nessa quarta (3)" não era lido como dia da semana.
2. **Tudo ou nada.** Com um corte pedido, o que ficou de fora é pergunta, não falha. Mas bastava um valor novo no texto para cada nome, data e número cortado voltar a ser falha.

## A regra

- **Valor que está numa citação da fonte** vira pergunta, com mensagem verdadeira ("está na fonte só dentro de uma citação; confira se aqui diz o mesmo"). Só quando alguma palavra vizinha veio junto: trocar "340 vagas" por "58 creches" continua sendo falha, mesmo que "58 famílias" esteja numa citação.
- **Um valor novo mantém como falha só os cortes do mesmo tipo**, os que ele pode ter substituído: quantidade com quantidade, data com data. O valor novo continua sendo falha.
- **Nome, citação ou endereço novo continua mantendo todos os cortes como falha**, como antes. Nome inventado é grave demais para afrouxar.
- Sem pedido de encurtar, a segunda parte não se aplica.

Dois testes da v0.11 foram reescritos, porque fixavam o "tudo ou nada" para data e quantidade. O texto continua reprovado nos dois. O teste do nome novo ficou como estava.

## Desenvolvimento

61 textos encurtados das sessões `v043-conf2`, com pedido de corte:

| | antiga | nova |
|---|---|---|
| textos reprovados | 18 | 13 |
| falhas no total | 197 | 103 |
| alterações plantadas que escapam (264) | — | 0 |

Sem pedido de corte, 80 textos de todos os tipos: 61 reprovados nas duas versões, nenhuma alteração perdida em 328.

## Conferência

Com `scripts/experiments/v046_requested_cuts.py`, depois deste commit, sem nenhuma sessão nova. São os textos encurtados que a Skill escreveu em `v042-conf`, `v042-conf2` e `v043-conf`: **167 textos de 92 fontes**, contados antes de escrever este plano. Nenhuma fonte está no desenvolvimento, e ninguém rodou esta medição neles.

Em cada texto o script planta alterações: três números e um dia da semana trocados, um nome trocado, um nome inventado e números trocados por outros que a fonte só tem em citação.

### Critérios

1. Textos reprovados com corte pedido: no máximo **80%** da antiga, e falhas no total no máximo **dois terços**. Se a antiga reprovar menos de 20 textos, não há o que provar, e reprova.
2. Texto reprovado só na nova: **nenhum**.
3. Alteração plantada que a antiga reprova e a nova não, ou em que o valor plantado deixa de ser falha: **nenhuma**.
4. Sem pedido de corte, todos os tipos de texto: **nenhum** muda de reprovado para outra coisa, e **nenhuma** alteração plantada se perde.
5. Leio cada texto que deixou de ser reprovado e cada valor que virou pergunta por estar numa citação. Valor que não diz o mesmo que a citação: no máximo **10%**. Valor errado que deixou de ser falha por outro motivo: **nenhum**.
6. Tempo: no máximo **15%** mais lento, pelo melhor de cinco rodadas alternadas.

Se um critério falhar, a mudança sai ou tem uma segunda tentativa, com textos novos.

## O que isso não prova

- Que o texto encurtado é bom. O `compare` só diz o que conferir.
- Que não há mais falha falsa em texto encurtado. Sobram as de causa, de negação e de modo ("deve", "pode"), que esta versão não toca.
- As alterações plantadas são simples. Um valor certo ligado ao fato errado, com palavras vizinhas parecidas, vira pergunta, não falha.
- Quem lê os valores é quem escreveu a regra.

## Primeira tentativa (`f7f4401`): reprovou

| critério | antiga | nova | limite | |
|---|---|---|---|---|
| 1. textos reprovados (167) | 78 | 73 | ≤ 62 | **reprovou** |
| 1. falhas no total | 739 | 490 | ≤ 492 | passou |
| 2. reprovado só na nova | — | 0 | 0 | passou |
| 3. alteração plantada que escapa (658) | — | 1 | 0 | **reprovou** |
| 4. sem pedido de corte (428 textos, 1.512 alterações) | 244 | 244, nenhuma perdida | iguais | passou |

Os critérios 5 e 6 não chegaram a ser medidos.

**Por que rendeu pouco.** Em 19 dos 73 textos só havia cortes, mantidos como falha por um nome "novo". Li todos os nomes: vários não eram inventados. Eram "SP" onde a fonte diz "São Paulo", "Chile" onde diz "chileno", "Ancelotti" onde escreve "Ancelloti", e "[Cargo]", uma lacuna que a Skill deixa para a pessoa preencher. Também havia valores que a fonte tem escritos de outro jeito: "1 de janeiro" e "1º de janeiro" eram duas datas diferentes para o `compare`, assim como "24/04" e "24 de abril".

**O que escapou.** "05" virou "6" num texto em que a fonte também tem "06". A versão antiga não via a troca; reprovava por acaso, por causa de outro valor novo.

## Segunda e última tentativa

Os 228 textos já medidos passaram a ser de desenvolvimento. Mudou:

- **O mesmo nome em outra forma** (sigla de um nome da fonte, sigla de estado, país dito pelo gentílico, a mesma grafia sem letra dobrada) e **lacuna entre colchetes** viram pergunta com mensagem própria e não seguram mais os cortes. Nome sem rastro na fonte continua segurando todos.
- **Datas e ordinais iguais.** "1º de janeiro" = "1 de janeiro", "24/04" = "24 de abril"; "1ª rodada" por "primeira rodada" é pergunta. Isto vale também sem pedido de corte.
- **Dia da semana** antes de "entre", "após" ou de uma data entre parênteses.
- **Mais rigor em dois pontos.** Ao lado de algo novo, um valor repetido mais vezes que na fonte conta como possível troca. E valor citado com outras palavras em volta deixou de ser perdoado por uma regra da v0.11.

| desenvolvimento | antiga | nova |
|---|---|---|
| textos reprovados, com pedido (228) | 96 | 72 |
| falhas no total | 936 | 447 |
| alterações plantadas que escapam (922) | — | 0 |
| sem pedido (508 textos, 1.840 alterações) | 305 | 305, nenhuma perdida |

**Amostra nova:** os textos encurtados que a Skill escreveu em `v042-dev`, `v042-dev2`, `v042-dev3`, `v042-dev4a`, `v042-dev5`, `v043-dev1` e `v043-dev3`. São 153 textos de 46 fontes, contados antes, nenhuma delas entre as 228 medidas. Serviram para escrever a Skill, nunca para esta regra. São menos fontes, com mais versões de cada uma: os textos não são independentes.

**Os critérios e os limites são os mesmos.** Uma precisão no critério 3: a troca conta como apontada se for falha o valor que entrou **ou** o que saiu. O script só procurava o que entrou, e acusava perda em "15 de setembro" → "16 de setembro" mesmo com o "15 de setembro" apontado como falha.

Se reprovar, a mudança sai, e a v0.46 fecha sem versão.

### Resultado da segunda tentativa (`ceb72d5`): reprovou

| critério | antiga | nova | limite | |
|---|---|---|---|---|
| 1. textos reprovados (153) | 54 | 44 | ≤ 43 | **reprovou** por um |
| 1. falhas no total | 714 | 113 | ≤ 476 | passou |
| 2. reprovado só na nova | — | 3 | 0 | **reprovou** |
| 3. alteração plantada que escapa (619) | — | 0 | 0 | passou |
| 4. sem pedido de corte (373 textos, 1.340 alterações) | 239 | 239, nenhuma perdida | iguais | passou |
| 6. tempo, melhor de cinco | 1,06 s | 1,06 s | ≤ 15% a mais | passou |

O critério 5, de leitura, não foi feito: a regra já estava fora.

Os três textos reprovados só na nova são versões da mesma notícia. Todos dizem "os dois", no sentido de "ambos", e a fonte só tem "dois" numa citação. Um dos dois pontos de "mais rigor" desta tentativa passou a tratar isso como número inventado.

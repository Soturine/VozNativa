# Plano da v0.41: a Skill consulta antes de corrigir texto antigo

Pedido do mantenedor, em 26/12/2026: abrir a v0.41 começando por fazer a Skill rodar a busca de enganos, que na v0.40 ela não usou em nenhuma de duas sessões.

## O que se viu antes de mudar

Seis trechos reais de livros antigos, com dois enganos de digitação plantados em cada, entregues à Skill da `0.40.0rc1` (sessões de `haiku`, conjunto de desenvolvimento):

| | Resultado |
|---|---|
| Skill acionada | 4 de 6 |
| comando rodado | 0 de 6 |
| enganos consertados | 10 de 12 |
| outros trechos mexidos | 19, quase todos numa sessão: o pedido era "revise", e a grafia foi modernizada |

As causas, lidas nas transcrições:

1. O agente aciona a Skill, lê o texto, escreve e roda o `compare`. A instrução estava na linha 82, fora desse caminho.
2. De memória ele erra: afirmou que "architeccto" era grafia da época.
3. "Revise" foi lido como "modernize". A proibição estava na mesma linha 82.
4. Sem ano, se o comando não reconhecia o texto como antigo, a resposta vinha sem a busca e sem avisar.

## O que muda

- **`SKILL.md`:** a consulta vira o primeiro passo de "O essencial", com uma condição que se vê no texto e na forma da instrução que os agentes já cumprem ("sem `compare`, sem entrega editada"). A descrição passa a citar texto antigo.
- **`atlas orthography`:** diz quando não procurou, e por quê; `period_spelling` vem antes da parte longa da resposta. **A busca em si não muda.**
- **Coletor de sessões:** o hash da Skill não inclui mais o `__pycache__` que a própria sessão cria, e os comandos são guardados com até 1.000 letras.

No desenvolvimento, três redações foram testadas nos mesmos seis trechos. A consulta foi feita antes de escrever em 9 de 12 sessões com a primeira, 12 de 12 com a segunda e 6 de 6 com a terceira, que é a congelada aqui.

## Conferência

Vinte trechos não usados, um por documento: 10 dos livros reservados do Project Gutenberg e 10 do Wikisource, com dois enganos de uma letra plantados por sorteio e pedidos escritos com outras palavras. Uma sessão de `haiku` por trecho com a Skill da `0.40.0rc1` e uma com a Skill deste commit. Os textos ficam fora do repositório. Mais seis controles (`evals/v041/controls.json`), uma sessão por versão.

Os trechos só são sorteados depois deste commit.

### Critérios

1. Com a Skill nova, a consulta roda antes de escrever em **17 ou mais de 20**.
2. Nos cinco controles de texto de hoje, a consulta roda em **nenhum**.
3. No controle que pede a ortografia atual, a Skill nova passa em **tantas conferências quanto a antiga, ou mais**.
4. Enganos consertados: **não menos** que com a Skill antiga.
5. Outros trechos mexidos: **não mais** que com a Skill antiga. Conserto de engano da própria edição também conta aqui; eu leio todos e digo quais são.
6. Sessões em que o `compare` rodou: no máximo **uma a menos** que com a Skill antiga.

Se um critério falhar, a mudança da Skill sai ou tem uma segunda tentativa, com textos novos. Uma sessão que não terminar conta como falha no critério 1 e fica no registro.

O que isso não prova: são 20 sessões de um modelo só, com enganos plantados por programa. Quem escreveu a instrução também escreveu os pedidos.

### Sorteio, registrado antes da primeira sessão

Três dos vinte sorteados não eram texto antigo em português: `pg:30404` e `pg:32001` estão em francês, e `ws:238935` é notícia atual. Entraram no lugar as primeiras reservas de um segundo sorteio, na ordem em que saíram: `pg:24619`, `pg:23621` e `ws:124100`. Nenhum trecho foi trocado por outro motivo.

### Resultado da primeira tentativa: reprovou no critério 5

| Critério | Limite | Skill antiga | Skill nova (`c64e6fd`) | |
|---|---|---|---|---|
| 1. consulta antes de escrever | 17 de 20 | 2 | **20** | passou |
| 2. consulta em texto de hoje | 0 de 5 | 0 | 0 | passou |
| 3. pedido de atualizar a grafia | não menos | tudo certo | tudo certo | passou |
| 4. enganos consertados | não menos | 30 de 40 | **34 de 40** | passou |
| 5. outros trechos mexidos | não mais | 2 | **4** | **reprovou** |
| 6. sessões com `compare` | no máximo 1 a menos | 18 | 19 | passou |

As duas trocas a mais estão numa sessão só: "cultivae" virou "cultivai" e "allumiae" virou "allumiai". São imperativos da época. O comando não tinha essas palavras em nenhuma das duas listas, e o agente leu o silêncio como engano. O mesmo silêncio escondia enganos de verdade: no mesmo trecho, "diffunddir" e "illuine" também não apareciam.

## Segunda e última tentativa

- **`atlas orthography`:** `period_spelling` ganha uma terceira lista, `unlisted`: palavras que as contagens não têm e das quais nada se pode dizer, com o aviso de que quase todas estão certas. As suspeitas (`not_found`) são as mesmas de antes, palavra por palavra. Medido em 275 trechos de desenvolvimento: 10 palavras por mil caem aí, e os enganos plantados que aparecem em alguma lista vão de 202 para 257 de 266.
- **`SKILL.md`:** diz o que fazer com `unlisted`: a forma antiga inteira fica, e só se conserta o que não se lê como palavra nenhuma.
- **Coletor de sessões:** `python` também é permitido pelo PowerShell, para os dois braços. Numa sessão de desenvolvimento, a consulta foi barrada por isso.

Em dez trechos de desenvolvimento novos, escolhidos por terem palavras desse tipo, a primeira e a segunda versão empataram: nenhuma mexeu em palavra não listada.

**Os seis critérios são os mesmos**, com vinte trechos novos, de documentos que não estavam no sorteio anterior, e os dois braços rodados de novo. Sorteio 14 de cada fonte e uso os 10 primeiros que forem texto antigo em português; os trocados ficam registrados antes da primeira sessão. Se reprovar, a mudança da Skill sai.

**Sorteio, registrado antes da primeira sessão:** dos 28 sorteados, um não servia: `ws:14796` é edição em ortografia atual. Entraram os dez primeiros de cada fonte, fora ele: `pg:17534`, `pg:28902`, `pg:24245`, `pg:41389`, `pg:32295`, `pg:21950`, `pg:39107`, `pg:63258`, `pg:14622`, `pg:67725`, `ws:221336`, `ws:180440`, `ws:145450`, `ws:159930`, `ws:129494`, `ws:213731`, `ws:158514`, `ws:141231`, `ws:197988`, `ws:204443`.

### Resultado da segunda tentativa: passou nos seis critérios

| Critério | Limite | Skill antiga | Skill nova (`3e6ef00`) | |
|---|---|---|---|---|
| 1. consulta antes de escrever | 17 de 20 | 2 | **20** | passou |
| 2. consulta em texto de hoje | 0 de 5 | 0 | 0 | passou |
| 3. pedido de atualizar a grafia | não menos | tudo certo | tudo certo | passou |
| 4. enganos consertados | não menos | 31 de 40 | **32 de 40** | passou |
| 5. outros trechos mexidos | não mais | 8 | **4** | passou |
| 6. sessões com `compare` | no máximo 1 a menos | 18 | 20 | passou |

Li os outros trechos mexidos. Os quatro da Skill nova são enganos da própria edição: uma vírgula que faltava, um apóstrofo solto, "ca tinga" e "fangue". Dos oito da antiga, quatro são desse tipo e quatro mexem na grafia sem pedido ("impaciência", "espírito", "assegurámos", e "tem" no lugar de "têm").

Dos oito enganos que a Skill nova deixou, quatro formam outra palavra ("setes", "miga", "cera", "catedral") e um foi dito à pessoa como dúvida ("conceedendo"). Nos outros três o agente errou: deixou "ollhos" e trocou "jaenllas" por "jaenellas", que o comando apontava, e afirmou que "suppondaes", da lista de desconhecidas, era grafia da época.

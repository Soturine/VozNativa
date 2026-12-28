# Auditoria da v0.66

Escrevi 152 frases inventadas com as formas que os livros escolares dão como erradas: "se ele propor", "tinha chego", "cujo o autor", "é necessário a presença". A v0.65 apontava 15.

## O que muda para quem usa

O `diagnose` passa a sugerir:

| no texto | sugestão |
|---|---|
| Se ele **propor** outro dia, aceite. | propuser |
| O ônibus já **tinha chego**. | chegado |
| **É necessário** a presença de todos. | necessária |
| **Tratam-se** de casos raros. | Trata-se |
| O livro **cujo o** autor morreu sumiu. | cujo |
| Fica **entre eu** e você. | mim |
| Viajei **há dois anos atrás**. | há dois anos |
| Não sei **oque** fazer. | o que |
| Os **cidadões** votaram. | cidadãos |
| O artigo **contêm** erros. | contém |
| Aberto das 8h **as** 18h. | às |
| Escreveu **à** respeito do tema. | a |
| Você saiu **porque**? | por quê |
| Não sei **aonde** ele está. | onde |
| Vamos assistir **o** jogo. | ao |
| O juiz assinou o **mandato** de prisão. | mandado |
| Os carros **foram vendido**. | vendidos |

Nada muda sozinho: são sugestões, e quem escreve decide. Em registro informal, "assistir o jogo", "há dois anos atrás", "é necessário a" e "foram vendido" não entram no plano de revisão como erro: são variantes comuns da fala.

Três correções no `compare`, que lia essas trocas como mudança de sentido:

- "porque" que abre ou fecha uma pergunta pede uma causa, não a afirma;
- "devido àquela obra" continua a ser causa;
- "oque preciso" já dizia necessidade.

Além disso, os marcadores de relação e de grau agora são lidos no plural como no singular: "estão ligado a" e "estão ligados a", "garantido" e "garantidos", "malsucedida" e "malsucedidas".

## Resultado

Na segunda tentativa, li 441 achados dos 17 tipos que ficaram, em páginas que ninguém tinha lido para estas regras: **438 certos** ([PLAN](PLAN.md#resultado-da-segunda-tentativa-17-tipos-passaram-três-saíram)). O pior tipo tem 8% de erro, em 13 achados.

A primeira tentativa reprovou em dois tipos: "Porque se chove…", que é resposta e não pergunta, e "a distinção entre eu e o outro".

Três tipos **saíram do programa**: "a aquela" errou 14% na segunda tentativa; "está meia cansada" e "segue anexo as fotos" não apareceram em três coletas, e sem medida não ficam.

Também apliquei as formas sugeridas em artigos que ninguém leu, para ver se o `compare` as toma por mudança de sentido. Na primeira vez reprovou duas de 3.186 fora de citação, e corrigi a causa. Na segunda, com outros artigos, **nenhuma de 2.951**.

## Limites

- "A caixa contêm" só é visto com o sujeito junto do verbo: 35 de 150 descuidos postos de propósito. "Das 8h as 18h", 32 de 147.
- `entre_mim` e `short_participle` têm sete e três casos lidos. É pouco.
- "Porque não vamos?" abre pergunta com "porque", o que é aceito em Portugal. O programa segue o uso do Brasil.
- Em "as casas foram vendido" a sugestão sai no masculino, "vendidos": a regra não olha o gênero do sujeito.
- Quem leu os achados foi quem escreveu as regras.
- Os textos são da Wikipédia, artigos e páginas de conversa. Redação de escola e e-mail não foram medidos.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

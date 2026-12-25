# Plano congelado da v0.37 (T2)

Fixado em 25/12/2026, antes de qualquer correção no repositório e antes de abrir as fontes da conferência. O commit deste plano é o **código congelado**; em `voznativa/` ele é o da `0.36.0rc1`.

## Como o alvo foi escolhido

Uma varredura do diagnóstico em 27.346 parágrafos da Wikipédia, de artigos e de conversa. As correções automáticas foram lidas à parte, em 36.283 parágrafos: 13, todas certas. Entre os avisos, o de **mudança de tempo verbal** é o que mais erra: 431 vezes, e quase nenhum dos 28 lidos apontava uma mudança de verdade.

## O problema

O aviso diz "a narração passa do pretérito ao presente: deslize ou presente histórico". Ele erra por dois motivos:

- **o analisador toma por verbo o que não é:** "não", "durante", "então". "Em 1858, os dinamarqueses cederam **formalmente** as ilhas" é lido como presente;
- **presente que só descreve não é mudança:** "O município foi criado em 1990. **Faz limite com** Macapá."

## Mudança (T3)

O aviso passa a exigir, na frase apontada:

1. um **verbo de acontecimento** no presente ("entra", "casa-se", "assume", de uma lista escrita para o projeto) ou uma passiva ("é elevada");
2. uma **marca de que a cena é a do passado**: data, "no ano seguinte", "pouco depois"; ou a frase continua com "ele", "ela" ou o mesmo nome da narração. Para a passiva, só a data;
3. nada que a torne geral ("hoje", "sempre", "desde", "se", "quando"), nem pretérito antes do verbo.

O analisador de verbos não muda: o `compare` depende dele. Nenhum aviso novo pode aparecer.

**Custo previsto:** o deslize sem marca nenhuma ("Ana abriu a porta. O vento entra forte.") deixa de ser apontado.

No desenvolvimento, 1.780 avisos em 110 mil parágrafos, ficam cerca de 20, quase todos certos. A regra foi ajustada neles: isso não prova nada.

## O que conta como certo

O aviso está certo quando a frase apontada **conta, no presente, um acontecimento da mesma narração passada**: "Em 1941 mudou-se para Lisboa. Em 1946 **casa** com…". Não importa se é deslize ou escolha: o aviso diz as duas coisas. Descrição, estado, costume, opinião, instrução e resumo de enredo que só começa depois não contam. **Na dúvida, conta como certo.**

## Conferência

Instrumento: `scripts/experiments/v037_tense_switch.py`, no mesmo commit. Fontes da Wikipédia de 01/12/2026 que ninguém abriu para este aviso:

- **artigos:** os primeiros 40.000 de três partes do dump (a partir das páginas 513.713, 1.629.225 e 6.524.909);
- **conversa:** as primeiras 40.000 páginas de discussão depois da 5.144.493, onde a varredura parou. É texto público de pessoas: fica fora do repositório e não é citado com autoria.

A lista junta três grupos, sem dizer de qual é cada aviso: até 300 sorteados do código congelado; até 120 em que a frase apontada abre com data, "depois" ou "ele/ela", porque os certos são raros; e até 80 dos que o novo mantém. No máximo dois por página. Leio tudo e registro os rótulos antes de contar.

## Critérios

Uma vez, código congelado contra o novo:

1. artigos: 97% ou mais dos falsos sorteados somem;
2. conversa: 97% ou mais dos falsos sorteados somem;
3. 60% ou mais dos certos, entre os sorteados e os que abrem com marca, continuam. Com menos de 10 certos lidos, conta como reprovado;
4. 75% ou mais dos mantidos que foram lidos estão certos, somando as fontes. Com menos de 20 para ler, conta como reprovado;
5. nenhum aviso novo, e nada mais muda no diagnóstico, com registro sem declarar e com registro formal;
6. conjuntos já lidos: nenhum tipo de erro injetado deixa de ser apontado; R9 sem linha perdida.

O critério 3 mede sobretudo mudanças **com marca**. As que não têm marca só aparecem no sorteio, e a regra as perde de propósito.

Falhou um, a mudança sai. Uma segunda tentativa só com fonte que ninguém abriu. Nenhum ajuste depois da conferência.

## Parada

Se passar: qualificação local com o pacote, CI manual, merge, tag e pre-release; a página se publica sozinha. Se não passar: merge só do registro.

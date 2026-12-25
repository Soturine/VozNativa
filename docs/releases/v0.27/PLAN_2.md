# v0.27: adendo ao plano (24/12/2026)

Escrito **antes** de qualquer conferência. O [plano](PLAN.md) continua valendo; muda só um dos conjuntos.

## O que aconteceu

Ao conferir a T3b nos conjuntos já lidos, um comando percorreu todos os `fire-trial*` da máquina e incluiu as 40 notícias de `cross-quotes` (ids `xn-`), coletadas minutos antes para a conferência. Vi ali o que a regra nova protegia antes de rotular as citações, o que o plano proíbe. As 40 deixam de ser conferência e passam ao desenvolvimento.

A leitura delas mostrou que a T3b não seguia o próprio plano: aceitava que só alguns parágrafos reabrissem as aspas, e juntava duas falas separadas por narração (`xn-0019`, `xn-0032`). A correção faz o código cumprir a regra escrita no plano. É a segunda e última tentativa da T3b.

## O que muda

| Papel | Antes | Agora |
|---|---|---|
| desenvolvimento | 40 conjuntos até a v0.26 | os mesmos, mais as 40 notícias `xn-` |
| conferência dirigida, entre parágrafos | 40 notícias `xn-` e até 40 passagens do Wikisource `xs-` | o que restar da mesma busca de notícias (`xo-`, até 40, comando `cross2`) e as mesmas passagens `xs-` |

As passagens `xs-` ainda não tinham sido coletadas quando isso aconteceu, e ninguém as leu. Os critérios não mudam.

A busca tem 95 páginas e a primeira coleta percorreu 71. Restam 24, então o segundo lote será pequeno, e a auditoria dirá o tamanho dele.

## Como ler o critério 5

O critério 5 usa o instrumento da v0.26, que casa só aspas do mesmo desenho. Num parágrafo com aspas misturadas, ele toma por citação a prosa entre duas falas, e deixar de protegê-la aparece como queda. No desenvolvimento, a T3a teve nove diferenças desse tipo, e li todas:

| Texto | O que era | Conta como queda? |
|---|---|---|
| `n9-0031`, `n13-0056`, `nf-0080` | narração entre duas falas | não |
| `n11-0013` | palavra tirada de dentro de uma citação misturada, agora apontada | não |
| `n8-0104` | citação reta com um ".br" reto dentro dela | **sim** |

Na conferência, leio cada diferença do mesmo jeito e publico a lista. Uma queda em citação legítima conta contra a T3a; prosa que deixou de ser protegida, não. `n8-0104` e `news-0050`, o mesmo caso de aspas retas dentro de aspas retas, ficam como limite conhecido: as duas tentativas da T3a já foram usadas.

## Ciência: 2014 dá lugar a 2023

Em 2014 quase tudo no SciELO tem licença não comercial: em 568 artigos lidos pelo coletor, 2 podiam ser usados. O conjunto `science-2014` foi abandonado sem nenhuma medida. No lugar entra `science-2023b`: os 120 artigos seguintes da caminhada de 2023, retomada de onde a v0.15 parou, com a mesma semente e sem repetir artigo de nenhum conjunto. O papel é o mesmo: controle das citações comuns e dos ganhos da v0.25.

# Plano da v0.88: o que se escreve com pressa

Aberta em 29/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de abrir os textos da conferência.

## O problema

Quem escreve com pressa deixa o acento de fora. Quando a palavra também existe sem ele ("eu inicio", "ele referencia", "ela esta aqui"), o programa se calava. Em perguntas e respostas de um fórum em português, passavam **todos** os 302 "no inicio", os 245 "especifico", os 237 "referencia" e os 187 "maquina" que procurei.

## O que muda

| No texto | Sugestão | Tipo |
|---|---|---|
| no **inicio**, um diretório **especifico**, na **maquina** | início, específico, máquina | `accent_in_context`, novo |
| não **ha** diferença, está **la** no servidor, **ai** deu certo | há, lá, aí | `accent_in_context`, novo |
| instalei e **esta** funcionando | está | `esta_estar`, forma nova |
| O problema **e** que ele não abre. | é | `e_is`, novo |
| todos os campos **tem** o mesmo nome | têm | `plural_accent`, forma nova |
| se alguém **poder** me ajudar, se **poderem** ajudar | puder, puderem | `future_subjunctive`, novo |

A palavra de antes decide: "**no** inicio" é o começo, "**eu** inicio" é o verbo. Tudo é sugestão, e o `compare` lê cada forma antes de ela ser oferecida.

"O problema e que" reprovou duas vezes na v0.87. A ideia nova: só vale quando "problema", "erro", "ideal" e poucas outras abrem a oração.

## Textos

O arquivo público do Stack Overflow em português: 627.855 parágrafos de prosa, sem código, cada um com licença CC BY-SA. As conversas foram divididas em quatro partes pelo número. As regras foram escritas na primeira. As outras três não foram abertas.

As regras também foram ajustadas em 585 mil parágrafos já conhecidos, quase todos da Wikipédia.

## Conferência

`scripts/experiments/v088_hurried.py`, parte `conf`. Leio até **50** achados de cada tipo, um por conversa, e só o que a v0.87 não dizia.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados, e `accent_in_context` no máximo **5%**. O tipo que passar disso sai, ou tem uma segunda tentativa na parte `second`. Caso duvidoso conta como errado.
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos.
3. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, em pelo menos 1.000 formas.
4. Achado da v0.87 que some sem outro no lugar: **zero**.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.87.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

## O que isso não prova

- Os textos são de um fórum de programação. Em texto revisado, os descuidos são mais raros, e o aviso falso pesa mais.
- Eu leio sozinho, sabendo qual regra apontou.
- Não sei quantos descuidos desses continuam passando.

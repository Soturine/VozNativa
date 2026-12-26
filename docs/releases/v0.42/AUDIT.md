# Auditoria da v0.42

A Skill foi testada em textos reais com pedidos do dia a dia. O defeito achado: quando o pedido é **fazer outro texto a partir deste** (resumo, e-mail, explicação para leigo), ela muitas vezes nem era usada. Reprovou na primeira conferência e passou na segunda.

## O que muda para quem usa

| Situação | Antes | Agora |
|---|---|---|
| "faz uma síntese disto", "explica para quem nunca ouviu falar" | o agente respondia sozinho, sem a Skill e sem conferir | a Skill é usada e o resultado é conferido |
| e-mail contando uma notícia | podia ganhar "avisem se virem algo relacionado no trabalho", que ninguém disse | frase sem trecho do original que a sustente sai |
| texto de estudo para leigo | "pode contribuir" virava "é essencial"; "a maioria" virava "quase ninguém" | a força e o número são conferidos frase por frase |

O motor não mudou: só o `SKILL.md` e a descrição do plugin.

## Resultado

Sessões reais (`haiku`), 90 textos públicos, uma sessão por versão. Plano, critérios e textos foram para o repositório antes da primeira sessão ([PLAN](PLAN.md)). As redações dos pedidos de e-mail, resumo e leigo não tinham sido usadas antes.

| E-mail, resumo e leigo (72 textos) | 0.41 | 0.42 |
|---|---|---|
| Skill usada | 41 | **72** |
| `compare` rodado | 26 | **59** |
| textos com erro de fato | 14 | **2** |

Outro modelo (`sonnet`) apontou os erros, lendo cada resultado sozinho e duas vezes. Eu classifiquei os trechos numa folha embaralhada, sem ver a versão, antes de contar.

Em oito pedidos que não são da Skill (código, tradução, contagem, inglês), ela não foi usada em nenhum, nas duas versões.

## Por que a primeira reprovou

"Resume em até três frases" acionava a Skill; "Faz um resumo curto" não. No desenvolvimento cada pedido tinha uma redação só. Com outra, a Skill nova foi usada em 2 de 30 resumos e explicações. O que decide é a descrição, e ela não falava desses pedidos com clareza.

## O preço

- **Tempo.** Um resumo passou de 23 para 92 segundos em média, e um e-mail, de 22 para 38. É o custo de conferir.
- **E-mail "curto" ficou mais longo:** 180 palavras contra 158. O juiz preferiu o da versão antiga em 9 casos e o da nova em 5.
- **Em "corrija os erros"**, o juiz preferiu a antiga em 4 de 6 textos, sem nenhum a favor da nova. A instrução para isso não mudou, e a primeira conferência deu 3 a 1 no mesmo sentido. Pode ser acaso; fica na fila.

## Limites

- Um modelo escreveu e outro, da mesma família, apontou os erros. Quem fez a mudança escreveu os pedidos e classificou a folha. Não houve revisão humana independente.
- São notícias, artigos científicos e textos de blog. Mensagem informal de verdade não entrou: nenhuma fonte permitida tem.
- Dois textos ainda saíram errados: num, a Skill escreveu um e-mail falando dos defeitos da notícia em vez de contá-la.

## Desvio da política de textos

No diagnóstico, enviei ao provedor do modelo textos de dois corpora sem checar antes a permissão. Nenhum entrou no repositório nem na conferência, e o sorteio agora só aceita fonte permitida ([PLAN](PLAN.md#desvio-da-política-de-textos)).

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

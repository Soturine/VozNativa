# Plano da v0.72: a palavrinha que não serve ao verbo ou ao nome do lado

Aberta em 27/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O defeito

Das 127 frases com descuidos do dia a dia que escrevi para a [v0.70](../v0.70/PLAN.md), o programa ainda se cala em 73. Boa parte é questão de gosto ou de registro ("vou no banco", "vi ele na feira"). Procurei as outras em 270 mil trechos já lidos e fiquei com as que têm resposta certa na própria frase:

| Tipo | Exemplo | Sugestão |
|---|---|---|
| `time_where` | "há casos onde a regra falha", "uma época onde" | em que |
| `it_was_me` | "não foi eu que abri" | fui |
| `missing_de` | "as músicas que você gosta" | de que |
| `half_adverb` | "a sala ficou meia escura" | meio |
| `written_apart`, já existente | "gente mal educada", "um mal entendido", "campanha mal sucedida" | mal-educada, mal-entendido, malsucedida |
| `verb_government`, já existente | "prefiro o chá do que o café" | ao: o aviso já existia, mas sem dizer a forma |

O aviso de "preferir" também acusava "prefiro um livro mais curto do que este", que compara dois livros e está certo. Agora cala.

Tudo entra como **sugestão**. Em texto informal os quatro tipos novos não contam como erro: são comuns na fala. Perto de grafia antiga, "meia" e "onde" se calam, porque os livros antigos escreviam assim.

## Desenvolvimento

As regras foram escritas sobre trechos já lidos. Li ali os 171 achados dos quatro tipos novos, 70 de "mal" e 60 de "preferir". Os falsos vinham de poucas causas, já corrigidas: "e era onde moravam", em que "era" é verbo; "aos cinco anos, onde foi criado", sem a vírgula; "as pessoas que gostam", que são quem gosta; "neste momento onde eu moro".

Nas 355 formas aplicadas, o `compare` só reprovou as que estavam dentro de aspas.

## Conferência

Depois deste commit, `v072_usage.py collect --split conf` colhe parágrafos em um terço das páginas (número divisível por três) de seis arquivos de artigos e dos dois de conversa da Wikipédia de 01/12/2026. As próprias regras escolhem os parágrafos, mais um em cada 300 ao acaso. Fica de fora toda página de que alguma rodada guardou trecho.

Leio até **50** achados de cada tipo e fonte, um por página, e no máximo três da mesma forma. De `written_apart` e `verb_government`, só o que a v0.71 não dizia.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`).
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos, e a página das regras diz que a medida é pequena. Tipo sem nenhum achado: sai.
3. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação, em pelo menos 1.000 formas (`--split forms`, que ninguém lê).
4. Achado da versão anterior que some sem outro no lugar: só os de "preferir" que comparavam duas coisas.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.71, na mediana de seis medidas, três em cada ordem.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Wikipédia não é redação de escola nem e-mail de trabalho.

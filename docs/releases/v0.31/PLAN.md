# Plano congelado da v0.31 (T2)

Fixado em 25/12/2026, antes de qualquer correção e antes de abrir as fontes de conferência. O commit deste plano é o **código congelado**; em `voznativa/` ele é o da `0.29.0rc1`.

## O problema

O mesmo da [v0.30](../v0.30/AUDIT.md): o PROOFREAD apaga sozinho a segunda de duas palavras iguais, também quando a repetição é do texto. Em 1.184 correções lidas em texto publicado, 393 estragam texto certo. A regra da v0.30 foi reprovada porque reconhecia exceções uma a uma, e a minha leitura das correções que ela mantinha foi superficial.

## Desenvolvimento

As duas metades da v0.30 passam a ser desenvolvimento, com **todas** as correções lidas: 2.414, das quais 776 são do texto e 1.638 são deslizes. O que a regra faz nelas foi medido antes deste plano, num protótipo fora do repositório, e consta abaixo como estimativa, não como resultado.

## Mudança (T3)

Um sinal geral e alguns de contexto. Onde houver sinal, a repetição deixa de ser corrigida sozinha: vira sugestão, ou nada quando não há repetição de fato.

1. **Vocabulário comum.** Uma lista das 20 mil palavras mais comuns, contada nas páginas de desenvolvimento do Wikinotícias e da Wikipédia (só palavras e ordem, nenhum texto). Palavra repetida fora da lista, sem terminação típica do português, vira sugestão: nome científico, estrangeirismo, sílaba.
2. **Nome científico** depois de palavra com maiúscula ou abreviatura, como na v0.30, menos as 3 mil palavras mais comuns.
3. **Gramática.** "Da da", "do do", "dos dos", "das das" depois de palavra que compara ou separa ("diferente", "dupla", "em vez", "próximo", "à exceção") ou de pontuação; "cada um um"; "o dia dia das".
4. **Letra citada como letra**, perto de "vogal", "alínea", "letra", "ditongo"; e item de lista ("d) e e)").
5. **"De de" antes de sobrenome** que começa por "de": quando o próprio texto o mostra depois de um nome ("Olivia de Havilland"), e uma lista curta.
6. **Pedaço de palavra** (apóstrofo, hífen opcional, abreviatura) e **número** ("no no. 1").
7. **Palavra de conteúdo** em verso, isolada entre pontuação, repetida igual mais de uma vez no texto, ou numa lista curta de expressões ("quarto quarto", "nem nem").
8. **Texto em ortografia antiga ou galego-português:** toda repetição vira sugestão.

Nenhuma repetição que hoje não é corrigida passa a ser. Teste vermelho antes; no máximo duas tentativas.

Estimativa no desenvolvimento, por site (repetições poupadas, deslizes mantidos, correções que estragam): Wikipédia 97,8%, 98,1%, 0,8%; Wikinotícias 75% (6 de 8), 99,0%, 0,5%; Wikisource 92,3%, 83,9%, 15,6%.

## Conjuntos de conferência

Três dumps de 01/12/2026 baixados com o hash conferido e nunca abertos: a segunda parte da Wikipédia (páginas 105.696 a 513.712, artigos mais antigos que os da v0.30), o Wikilivros e o Wikiquote. O hash do número da página divide cada um em duas metades: `first` confere a primeira tentativa; `second`, a segunda, se houver. A divisão está em `scripts/experiments/v031_doubled.py`, no mesmo commit.

**Texto antigo não é conferido.** O Wikisource já foi todo lido, e não há outro acervo antigo sem leitura nesta rodada. A melhora ali fica como estimativa de desenvolvimento.

**Leitura antes da medida:** leio toda correção que o código congelado faz na metade em uso e registro, com o hash da lista, as que são do texto. Só depois rodo o código novo. "Do texto" quer dizer que as duas palavras pertencem a ele. Na dúvida, conta como deslize.

## Critérios

Os mesmos da v0.30, uma vez, código congelado contra o novo, somando os três sites:

1. **Texto certo:** das repetições que são do texto, 90% ou mais deixam de ser corrigidas sozinhas.
2. **Deslizes:** dos deslizes que o código congelado corrige, 97% ou mais continuam corrigidos.
3. **Precisão:** das correções que o código novo ainda faz, no máximo 2% estragam texto certo.
4. **Nada novo:** nenhuma repetição que o congelado não corrigia passa a ser corrigida.
5. **Conjuntos já lidos:** nenhum tipo de erro injetado cai em percepção, exceto a repetição, que pode virar sugestão nos casos acima; R9 sem linha perdida.

Publico os números por site. **Se qualquer critério falhar, a mudança sai da versão.** Nenhum ajuste depois da conferência que o usou.

## Parada

Se passar: qualificação local com o pacote, CI manual, merge, tag, pre-release e página. Se não passar em duas tentativas: merge só do registro, sem versão, e o alvo não volta sem uma ideia diferente.

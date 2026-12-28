# Plano da v0.69: a falta de acento, só em texto corrido

Aberta em 27/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência. É outra tentativa da [v0.67](../v0.67/PLAN.md), que reprovou duas vezes e fechou sem versão.

## O defeito

"A policia fechou a rua", "voce", "votacao", "excessão", "atravez": o `diagnose` não diz nada. São os descuidos mais comuns que achei em texto de gente, e a v0.67 os apontava com 7% de erro, acima do limite de 5%.

## Por que a v0.67 errava

Ela corrigia palavra por palavra. Depois da primeira conferência, 45 dos 47 erros em artigos sumiram; em artigos novos vieram outros 17, com outras palavras e a mesma causa: título, ficha, frase de outra língua, livro ou citação antigos. Aumentar a lista de exceções não resolve.

## A ideia

Acusar só em **texto corrido em português de hoje**. O aviso sai apenas quando o lugar da palavra permite:

- não é linha de lista, título nem campo de ficha;
- não está dentro de aspas;
- a frase tem pelo menos duas palavras conhecidas do português, além da acusada;
- as duas palavras de cada lado são conhecidas, ou têm terminação portuguesa clara;
- não vem logo depois de uma palavra com maiúscula no meio da frase ("Vinlad insula");
- não há ano até 1939 por perto.

Nenhuma dessas condições depende de qual palavra foi acusada. As listas da v0.67 ficam como estavam; entrou só "lyric video" entre os nomes ingleses de vídeo.

Continua tudo como **sugestão**.

## Desenvolvimento

Os 659 achados lidos nas duas conferências da v0.67 viraram material de desenvolvimento. Das 78 acusações erradas, ficam 7. Das 581 certas, ficam 432 (74%): esse é o preço do silêncio.

Isso não basta como prova, porque a ideia nasceu desses textos. Li então 144 achados sorteados em outros 52.495 parágrafos, das coletas da v0.37 e da terceira medida da v0.65: um errado ("lyric video") e um duvidoso ("disfrutar"). Também são textos de desenvolvimento.

O `compare` aceitou as 3.112 formas aplicadas nos textos da segunda conferência da v0.67.

**Quanto as regras veem.** De 150 acentos tirados de propósito em textos corretos, 106; de 150 erros de grafia, 91. A v0.67 via 128 e 110.

O tempo do `diagnose` subiu 3% sobre a v0.68, na mediana de seis medidas.

## Conferência

Depois deste commit, `v069_spelling.py collect --split conf` colhe parágrafos que tenham alguma palavra das duas listas, nas páginas de número ímpar dos artigos 2880805 a 4380804 e 6524909 a 8024908 e das páginas de conversa até 4946062, da Wikipédia de 01/12/2026. A v0.67 não usou esses arquivos; outras rodadas usaram, para outras regras. Fica de fora toda página de que alguma rodada guardou trecho. Leio até **100** achados de cada tipo e fonte, um por página.

### Critérios, os mesmos da v0.67

1. Cada tipo: no máximo **5%** de achados errados, somadas as fontes. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`, as páginas pares).
2. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação e de código, em pelo menos 1.700 formas.
3. Achado da versão anterior que some sem outro no lugar: **zero**.
4. Tempo do `diagnose`: no máximo **5%** a mais que na v0.68, na mediana de seis medidas, três em cada ordem.
5. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Um achado é errado quando a frase estava certa ou quando a forma oferecida não serve ali. Conta como errado o que está em outra língua, em título, em citação, em campo de ficha ou na grafia da época, se a palavra estava certa ali.

## Resultado: os dois tipos passaram

122.952 parágrafos novos, dos quais 30.000 sorteados para a medida. Li 333 achados.

| Tipo | Errados | | Limite |
|---|---|---|---|
| `missing_accent` | 5 de 200 | 2,5% | 5% |
| `misspelling` | 5 de 133 | 3,8% | 5% |

Na v0.67, com as mesmas listas e sem a exigência de texto corrido, os dois erravam 7%.

Os dez errados: "arte e manha", "carreira de acessoria" (era "assessoria"), "a mulher copula com", "video blogging", dois textos que falavam da própria grafia ("foi digitado ciencias, sem acento"), uma citação antiga ("por detraz do cemitério"), duas vezes "disfrutar", que os dicionários aceitam, e "acresentado" no lugar de "acrescentando".

Das 3.162 formas aplicadas, o `compare` reprovou quatro, todas dentro de citação (três em linhas que começam com ">"). Nenhum achado anterior sumiu.

Depois da leitura, três correções que só calam ou melhoram a forma: "copula" pede artigo antes; "acessoria" e "disfrutar" saíram das listas; em "eleições presidencias" a sugestão é "presidenciais", e não "presidências".

## Qualificação

| critério | limite | resultado |
|---|---|---|
| 1. achados errados, por tipo | 5% | 2,5% e 3,8% |
| 2. forma oferecida que faz o `compare` reprovar, fora de citação | zero | zero em 3.162 formas |
| 3. achado da versão anterior que some | zero | zero |
| 4. tempo do `diagnose` | +5% | 4,1% (mediana de seis medidas) |
| 5. suíte inteira; nada corrigido sozinho | — | passa |

## O que isso não prova

- Quem leu os achados foi o agente que escreveu as regras; não houve revisão de outra pessoa.
- Os textos são da Wikipédia, artigos e páginas de conversa. Redação de escola, e-mail e rede social não foram medidos.
- Palavra que existe sem o acento ("esta", "pais", "secretaria") não é vista por estas regras.
- Em lista, título e citação a regra se cala, mesmo quando falta o acento.

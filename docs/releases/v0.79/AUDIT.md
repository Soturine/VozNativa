# Auditoria da v0.79

Esta versão não traz regra nova. Ela conta mais duas vezes quantos avisos do `diagnose` são falsos em textos que alguém já revisou e publicou, e corrige as causas.

## Resultado: a taxa continua acima do limite

Li todos os avisos em dois sorteios de 870 textos inteiros, que ninguém tinha lido para o projeto:

| | Avisos | Falsos | Por 10 mil palavras |
|---|---|---|---|
| primeira leitura | 437 | 56, ou **12,8%** (10,0% a 16,3%) | 0,61 |
| segunda leitura, com as causas da primeira já corrigidas | 350 | 32, ou **9,1%** (6,6% a 12,6%) | 0,35 |

O limite do projeto é 8%. **As duas reprovaram.**

**A queda não é mérito das correções.** Nos textos da segunda leitura, a v0.78 dá 351 avisos e erra em 33 (9,4%). A diferença veio dos textos sorteados. As causas de um sorteio quase não se repetem no seguinte.

O tipo de texto pesa mais que a versão: na segunda leitura foram 18 falsos em 97 nos artigos científicos, 13 em 179 nas reportagens e 1 em 74 nas notícias.

## Uma correção automática estava errada

Das nove que o programa faria sozinho na segunda leitura, uma estragava o texto: numa citação em francês, "difficile à maîtriser" virava "difficile a maîtriser". O programa já calava em frase francesa, mas aquele pedaço era curto demais para ser reconhecido. Agora ele vai com o parágrafo.

## O que muda para quem usa

O programa deixa de avisar em casos como estes, que estavam certos:

| no texto | o aviso falso |
|---|---|
| "os medida", gíria repetida no texto todo | falta de plural |
| "0,34 kg kg⁻¹", "onda de de Broglie", "um/a candidato/a a dirigente" | palavra repetida |
| "uma origem que a distancia da mãe", "sempre que eu digito" | falta de acento |
| "considerou-se como referência a rotina atual" | falta de crase |
| "Tem mulheres que…", na fala de uma entrevistada | prefira "há" |
| "termo-chave" | pedia "termochave" |

## Depois das correções

Relidos, os 350 avisos da segunda leitura ficam com 13 dos 32 falsos e com todos os 318 certos. **Isso não é medida**: as correções foram feitas olhando para eles.

## Limites

- **Nenhum documento do projeto promete uma taxa.** O que há são três leituras: 12,6% (v0.76), 12,8% e 9,1%.
- `missing_accent` (6 falsos em 56) e `repeated_word` (3 em 25) passaram de 10% e continuam como notas.
- `singular_crase`, a crase que falta em "em relação a última compra", errou 3 em 14. Somada à leitura da v0.76, são 3 em 28. Continua como sugestão.
- Quem leu os avisos foi quem escreveu as regras.
- Textos publicados têm poucos descuidos. Num rascunho a conta é outra, e não foi feita.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

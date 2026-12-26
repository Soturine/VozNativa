# Segunda e última tentativa da v0.38 (T5)

Fixada em 25/12/2026, antes do commit da regra corrigida e antes de abrir as fontes. O [plano](PLAN.md) continua valendo; aqui está só o que muda.

## A primeira conferência reprovou

347 avisos lidos às cegas, com os rótulos registrados antes da contagem (`evals/v038/LABELS.json`, `d5b21d0`).

| Critério | Resultado | Limite | |
|---|---|---|---|
| 1. falsos que somem, artigos | 91 de 127 (71,7%) | 75% | **reprovou** |
| 2. falsos que somem, conversa | 15 de 27 (55,6%) | 60% | **reprovou** |
| 3. certos que continuam | 185 de 193 (95,9%) | 97% | **reprovou** |
| 4. mantidos que estão certos | 115 de 140 (82,1%) | 85% | **reprovou** |
| 5. nada mais muda | 0 aviso novo, 0 outra mudança | 0 | passou |
| 6. conjuntos já lidos | 15 deslizes injetados deixam de ser apontados em 349 | nenhum | **reprovou** |

A causa é uma só: as listas foram escritas de cabeça. "Os ataque", "as conta" e "os papéi" passavam por verbo ou palavra estrangeira, e verbos comuns ("os abale") faltavam.

## O que muda na regra

- **As listas saem do uso real**, contado em páginas já abertas: os verbos que aparecem com pronome ("colocá-los") e as palavras que fazem plural depois de "os" e "as". Palavra que faz plural nunca é tomada por verbo.
- **Consoante dobrada** não basta para ser palavra estrangeira: é também grafia antiga ("soffrimento").
- **Mais formas que não são substantivo:** pretérito em -ou e -iu, "acerca", "convosco", "sobretudo".

## Conferência

O mesmo instrumento e o mesmo código congelado, com as páginas `second`, que ninguém abriu para este aviso. A amostra não muda.

## Critérios

Os seis do [plano](PLAN.md#critérios), com os mesmos limites. O critério 6 é medido de novo com a regra corrigida; como os dez conjuntos serviram para achar a causa, passar nele não prova nada além de não haver perda ali. Falhou um, a mudança sai e a rodada fecha sem versão. Não há terceira tentativa.

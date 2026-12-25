# Auditoria da v0.37

O `diagnose` avisava que a narração "passa do pretérito ao presente", e quase sempre errava: tomava "durante" e "não" por verbos, e em "O município foi criado em 1990. **Faz limite** com Macapá" não há mudança nenhuma. **A mudança entra na versão**, na segunda tentativa. A primeira reprovou em um critério.

A ordem dos registros, cada um com o seu commit:

| Etapa | Primeira tentativa | Segunda tentativa |
|---|---|---|
| plano | [PLAN.md](PLAN.md), `a397b70` | [PLAN_3.md](PLAN_3.md), `ddcc2f8` |
| regra | `954caa3` | `ffa4950` |
| leitura, antes de contar | [rótulos](../../../evals/v037/LABELS.json), `268ff78` | [rótulos](../../../evals/v037/LABELS_2.json), `a83f38f` |

A evidência bruta fica em `../v012-integral-evidence/v037-*`, com selo de hashes.

## O que muda para quem usa

| Texto | Antes | Agora |
|---|---|---|
| "Ana abriu a porta. Ana **entra** na sala e acende a luz." | aviso | aviso |
| "Davi vendeu o hotel. Em 1946 Davi **se casa** com uma pianista." | aviso | aviso |
| "O município foi criado em 1990. Faz limite com três cidades." | aviso | nada |
| "O prefeito assinou a lei. O comércio não abriu naquele dia." | aviso | nada |

O aviso continua sendo só sugestão. Nenhum texto muda sozinho por causa dele, nem antes nem agora.

## As duas conferências

As fontes são da Wikipédia de 01/12/2026: artigos e páginas de discussão que ninguém tinha aberto para este aviso, sem página em comum entre as conferências. A lista foi lida inteira antes de qualquer contagem: 427 avisos na primeira, 548 na segunda.

| Critério | Limite | Primeira | Segunda |
|---|---|---|---|
| 1. artigos: falsos que somem | 97% | 192 de 192 | 196 de 196 |
| 2. conversa: falsos que somem | 97% | 100 de 100 | 100 de 100 |
| 3. certos que continuam | 60%, com 10 ou mais lidos | 6 de 13 (46,2%), **reprovado** | 11 de 16 (68,8%) |
| 4. mantidos lidos que estão certos | 75%, com 20 ou mais lidos | 51 de 60 (85,0%) | 51 de 60 (85,0%) |
| 5. avisos novos, ou outra mudança no diagnóstico | nenhum | nenhum | nenhum |
| 6. dez conjuntos já lidos | nenhum tipo deixa de ser apontado; R9 sem perda | cumprido | cumprido (R9: 4.691 linhas, nenhuma perdida) |

**O que reprovou a primeira:** a regra calava demais. A lista de verbos era curta, e só ano ou "depois" valia como marca da cena. A segunda aceita também dia, mês e "no mesmo ano", com mais verbos.

## Uma lista descartada

Antes da primeira conferência, uma lista foi jogada fora sem rótulo nem contagem: a coleta tinha rodado com o código novo, e não com o congelado. O instrumento passou a recusar esse engano, e as páginas foram trocadas. A regra não mudou ([PLAN_2.md](PLAN_2.md)).

## Limites da medida

- **A leitura não foi toda às cegas.** A lista não dizia de que grupo era cada aviso, mas a ordem entregava: depois do item 424 da segunda, os artigos são só os que a regra nova mantém. Isso foi visto depois da contagem. No trecho misturado, 13 dos 17 mantidos estão certos (76,5%), pouco acima do limite. A primeira lista foi montada do mesmo jeito.
- **Poucos certos.** O critério 3 mede 16 avisos na segunda conferência; com 2 a menos, teria reprovado.
- **Dúvidas contam como certas,** como manda o plano: 6 na primeira e 5 na segunda. Contadas como erradas, a segunda daria 46 mantidos certos em 60 (76,7%), e o critério 3 não mudaria.
- **Nada se mede sobre conversa.** Nenhum aviso de lá estava certo, e a regra não mantém nenhum.

## O custo aceito

- **Quase um em cada três avisos certos se perde** (5 de 16). Dois têm verbo fora da lista ("deixa", "institui"); dois, uma data que a regra não reconhece ("nesse período", "concede, em 1940,"); em um, o pretérito da frase anterior não foi reconhecido ("esteve"). A mudança sem marca nenhuma, como "Ana abriu a porta. O vento entra forte.", também se perde, de propósito.
- **Dos que ficam, cerca de um em sete está errado** (9 de 60), quase sempre em resumo de enredo ou em frase que descreve uma obra.

## O que esta rodada não prova

Quem leu e rotulou os avisos foi o agente que escreveu o código. Todo o texto vem da Wikipédia. Não houve revisão humana, e a 1.0 continua dependendo de H1 e H2.

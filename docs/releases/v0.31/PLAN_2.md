# Segunda tentativa da v0.31 (T3)

Fixado em 25/12/2026, no mesmo commit do código e antes de abrir a metade `second` da conferência. É a última tentativa que o [plano](PLAN.md) permite. Os critérios são os mesmos.

## A primeira tentativa foi reprovada

Metade `first`, 1.505 correções do código congelado, todas lidas e registradas antes da medida ([rótulos](../../../evals/v031/LABELS.json)): 499 são do texto e 1.006 são deslizes.

| Site | Repetições do texto poupadas | Deslizes mantidos | Correções que ainda estragam |
|---|---|---|---|
| Wikipédia, parte 2 | 89,2% | 97,6% | 4,0% |
| Wikilivros | 86,3% | 94,5% | 13,6% |
| Wikiquote | 90,7% | 91,4% | 8,6% |
| **Soma** | **88,6%** (mínimo 90%) | **96,8%** (mínimo 97%) | **5,5%** (máximo 2%) |

No código congelado, 33,2% das correções estragam texto certo. A tentativa derruba essa taxa, mas falha nos critérios 1, 2 e 3. Os critérios 4 e 5 passaram.

## O que muda

A mesma regra, com mais sinais de contexto. Nenhum vem de um caso isolado sem forma geral, a não ser as listas curtas de sobrenomes e de expressões.

1. **Pedaço de palavra:** letra escrita como entidade HTML, fim de endereço (".com com"), asterisco de censura, letra depois de barra ou parêntese ("aluno/a a uma"), "de a a b".
2. **Palavra gramatical onde artigo não cabe:** antes de ponto ou vírgula, ou sozinha numa linha (resposta de exercício).
3. **Grafia que o português não usa** ("long long"), e as duas palavras separadas por tabulação ou três espaços (colunas de uma tabela).
4. **"Da da", "do do":** mais palavras que comparam ("além", "10%", "quanto").
5. **"De de":** antes de "la", "las", "lo"; o sobrenome só conta quando o nome antes dele não traz já outro "de" ("o Duque de de Borba" volta a ser deslize).
6. **Expressões:** "tinha de de alguma forma", "boca boca", "esconde esconde", "classe média média", "o ônibus para para um almoço".

## Desenvolvimento

A metade `first` passa a ser desenvolvimento. Para não ajustar a regra só ao que ela já mostrou, li também quatro amostras de fontes que não estão na conferência, baixadas de 01/12/2026 com o hash conferido: Wikipédia partes 3 e 4, Wikiversidade e Wikivoyage. SHA-1: `2c7270ee744214f6e38a37b7aa23e4f40a789bda`, `98aea38f250618f24154e7ddf65b6c0f0089bf1e`, `b7fbaff8203d7d23e5eff40ae173d4289dc69405`, `f1d90fcee6379170b12ce0e19688f748c58f482b`.

Cada amostra foi medida com a regra do momento **antes** de servir para ajustá-la. Só esta coluna é uma estimativa honesta; a seguinte já conhece o texto.

| Amostra | Correções | Antes do ajuste: poupadas, deslizes mantidos, estragam | Regra final |
|---|---|---|---|
| Wikipédia 3, Wikiversidade e Wikivoyage, 1ª metade | 1.516 | 91,4%, 98,3%, 2,7% | 98,3%, 98,3%, 0,5% |
| as mesmas, 2ª metade | 1.444 | 89,9%, 97,7%, 2,5% | 96,9%, 97,7%, 0,8% |
| Wikipédia 4 | 1.449 | 94,2%, 98,3%, 1,7% | 96,6%, 98,3%, 1,0% |

Somando todo o desenvolvimento: 97,2%, 97,5%, 1,1%. A folga no critério 3 é pequena, e o Wikilivros é o site mais difícil (95,3% dos deslizes no próprio desenvolvimento). A conferência pode reprovar.

## Conferência

Metade `second` da Wikipédia 2, do Wikilivros e do Wikiquote, com o procedimento do plano: medir só o código congelado, ler todas as correções, registrar as que são do texto, fazer o commit, e só então rodar o código novo. O critério 5 é refeito com o código deste commit.

Se falhar, a mudança sai, e o alvo não volta sem uma ideia diferente.

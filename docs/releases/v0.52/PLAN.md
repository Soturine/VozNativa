# Plano da v0.52: o "não" que entrou no resumo sem ninguém ver

Aberta em 26/12/2026, logo depois da v0.51, por ordem permanente do mantenedor.

## O defeito

Na conferência da v0.51, um modelo inverteu uma afirmação em 150 resumos, e o `compare` reprovou 51. Três dos que passaram não tiveram nenhum aviso novo:

- "será necessário pacificar" → "**não** será necessário pacificar";
- "os resultados devem orientar" → "os resultados **não** devem orientar";
- "o atleta foi contratado" → "o atleta **não** foi contratado".

O `compare` conta os "não" do original e os do texto. Num resumo pedido, vários saem com os trechos cortados, e o que entrou se perde na conta. Também passa o contrário: "não pode viajar" → "pode viajar", quando outro "não" veio de outro trecho.

## A regra

Só com corte pedido (`--shorten-request`). Em vez de contar, o `compare` procura a mesma afirmação nos dois textos: a palavra logo depois do "não" e as que estão em volta.

- O original afirma e o texto nega: falha `claim_denied`, "o texto nega o que o original afirma".
- O original nega e o texto afirma: falha `denial_dropped`, "o texto afirma o que o original nega".

"Negou ser" e "recusou-se a assinar" contam como "não". Não contam "não só", "mais do que nunca", "ou não", "se não" e "não superior a". Se um dos textos diz as duas coisas, ou nega com outra palavra ("discorda", "deixou de", "sem"), não há falha.

A regra só acrescenta. Nenhuma falha de hoje deixa de aparecer, e sem pedido de corte nada muda.

## Desenvolvimento

1.476 textos encurtados das conferências anteriores. As alterações são contadas só nos 1.148 que a versão de hoje não reprova sem elas:

| | 0.51 | nova |
|---|---|---|
| "não" posto numa frase (2.209) | 69% | **87%** |
| "não" tirado de uma frase (628) | 44% | **73%** |
| negações escritas por um modelo (76) | 51% | **72%** |
| textos entregues reprovados (1.476) | 328 | 333 |

Li os 5 textos reprovados só pela nova. Os cinco estão certos, e o alarme é falso.

A primeira versão da regra reprovava 27 a mais. As exceções acima vieram da leitura deles, e por isso só a conferência diz quanto a regra erra em texto novo.

## Conferência

Quase não restavam notícias sem uso. `scripts/v052_build_conference_corpora.py` continua a caminhada pelo Wikinotícias de onde a v0.28 parou, sem mostrar texto nenhum. Depois deste commit, `v051_moved_words.py draw` sorteia 160 notícias que nenhuma rodada usou, e uma sessão real da Skill publicada (`0.51.0rc1`) escreve um resumo e um e-mail de cada uma. Um modelo inverte uma afirmação em 120 dos textos, com redação própria.

### Critérios

1. "Não" plantado, nos textos que a versão de hoje não reprova: a nova acusa pelo menos **80%** dos postos e **62%** dos tirados.
2. Negações escritas pelo modelo, nos mesmos textos: a nova acusa pelo menos **62%** e **8 pontos** a mais que a de hoje.
3. Textos entregues que só a nova reprova, lidos um a um: os que estão certos são no máximo **1,5%** dos encurtados.
4. **Nenhuma** falha de hoje desaparece.
5. Sem pedido de corte, os relatórios são **iguais**.
6. Tempo: no máximo **15%** mais lento, pelo melhor de cinco rodadas alternadas.

Se um critério falhar, a regra sai ou tem uma segunda tentativa, com textos novos.

## O que isso não prova

- São notícias, e um só modelo escreveu as sessões e as inversões.
- As alegações que viram fato ("segundo a imprensa, teria contratado" → "contratou") e as causas inventadas continuam passando. Ficam para a rodada seguinte.

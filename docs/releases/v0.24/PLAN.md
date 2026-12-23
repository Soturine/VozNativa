# Plano congelado da v0.24 (T2)

Este plano foi fixado antes de qualquer correção e antes de qualquer leitura do décimo primeiro conjunto. O commit deste plano é o **código congelado**: uma worktree nesse commit mede o estado de partida com o mesmo script (`scripts/experiments/v024_conference.py`) que mede o código novo.

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento (já lidos) | os 23 da v0.23, mais `news-tenth`, `science-2015`, `football` e `species` |
| Conferência (nunca lidos) | `news-eleventh` e `science-2014`, como nas rodadas anteriores |
| Conferência dirigida (nunca lida) | `crase-news` e `crase-speech`: notícias e discursos com "à" antes de palavra em -ar, -er ou -ir |

A regra foi commitada em `35c34f4`, antes de qualquer download. Os dois estratos dirigidos são escolhidos pela **forma** da palavra, e não por uma lista: assim trazem também palavras que a correção não conhece. Eles dizem se a regra funciona, e não com que frequência o caso ocorre. Nada disso é o holdout independente da 1.0.

## Causa

Depois de "à", a regra toma por infinitivo toda palavra em -ar, -er ou -ir, com exceção de "mulher" e "colher". Isso tem dois efeitos:

- **estraga texto certo:** em "à líder", "à titular", "à militar" e "relacionadas à escolar", a correção automática tira a crase. Em 12 frases sintéticas certas, estragou as 12;
- **deixa passar erro:** a exceção da v0.22 toma por adjetivo toda palavra seguida de algo parecido com substantivo feminino. Com isso, "à tomar vacina", "à ser usada", "à olhar para ela" e "à qualquer medida" passam sem aviso. Nos 3.238 textos já lidos, 347 de 3.522 crases injetadas antes dessas palavras não são percebidas (parte é legítima, como "à mulher").

## Mudança (T3)

O adjetivo em -ar e o nome de dois gêneros são uma classe pequena; o infinitivo é a classe aberta. A regra passa a separar três casos:

| Palavra depois de "à" | Resposta |
|---|---|
| adjetivo ou nome que não é infinitivo usual ("escolar", "familiar", "titular", "líder", "repórter"), com ou sem prefixo ("cardiovascular") | nenhum sinal |
| palavra que é adjetivo ou nome e também infinitivo ("auxiliar", "militar", "regular") | nenhum sinal; **sugestão**, sem correção automática, quando vem depois um determinante ou pronome que pode ser objeto ("à regular o preço") |
| "partir", "qualquer" e as demais palavras | erro com correção automática. Exceção: palavra em **-ar** seguida de um possível substantivo feminino ("à tomar vacina") vira **sugestão**, porque pode ser um adjetivo que a lista não tem |

Em -er e -ir não há adjetivo comum, então a palavra seguinte não importa ("à ser usada" é erro). "Para" e "contra" deixam de contar como substantivo feminino.

Perdas aceitas: "voltou à regular o preço" deixa de ser corrigido sozinho, e "passou à auxiliar crianças" passa sem aviso.

Teste vermelho antes da correção, no máximo duas tentativas.

## Critérios no desenvolvimento

- **Erros injetados (semente 18):** nenhum tipo cai em nenhum corpus.
- **Crase publicada:** nenhuma crase certa é tirada pela correção automática; leio todos os casos.
- **Crase injetada:** o novo percebe mais erros que o congelado; leio todo caso que deixa de ser percebido.
- **Sinais em texto publicado:** leio e reporto cada um que mude.
- **Suíte e R9:** a suíte passa, e o R9 não perde linha.

## Conferência (T4): uma vez, código congelado contra o novo

Roda depois do T3 commitado, com o código novo fixado numa worktree. **Nenhum ajuste depois dela.**

1. **Erros injetados** (semente 18): nenhum tipo cai.
2. **Sinais em texto publicado:** leio cada sinal dos dois códigos. O novo não perde deslize real que o congelado pega, e os falsos alarmes não aumentam.
3. **Gênero e planner:** sem mudança esperada fora da crase; reporto as contagens.
4. **R9** nos quatro conjuntos: nenhuma linha perdida em relação ao congelado.
5. **Crase publicada:** leio todos os casos dos quatro conjuntos. As crases certas tiradas pela correção automática têm de ser **menos** que no congelado; reporto cada uma que restar, com a palavra que faltou na lista.
6. **Crase injetada:** o total percebido não cai em nenhum conjunto; leio os casos perdidos.

Se o critério 5 ou 6 falhar, a correção não entra na candidata.

## Parada

Depois da conferência, a rodada fecha. A tag e a pre-release dependem da confirmação do mantenedor, e a v0.25 não abre sozinha.

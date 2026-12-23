# Plano congelado da v0.23 (T2)

Este plano foi fixado antes de qualquer correção e antes de qualquer leitura do décimo conjunto. O commit deste plano é o **código congelado**: uma worktree nesse commit mede o estado de partida com o mesmo script (`scripts/experiments/v023_conference.py`) que mede o código novo.

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento (já lidos) | os dezenove da v0.22, mais `news-ninth`, `science-2016` e os dois estratos de fala |
| Conferência (nunca lidos) | `news-tenth` e `science-2015`, como nas rodadas anteriores |
| Conferência dirigida (nunca lida) | `football` (páginas de futebol) e `species` (artigos com nome científico repetido) |

A regra dos quatro conjuntos novos foi commitada em `4197fbd`, antes de qualquer download. Os dois dirigidos existem porque as conferências da v0.21 e da v0.22 não tinham os casos corrigidos. Eles dizem se uma regra funciona, e não com que frequência o caso ocorre. Nada disso é o holdout independente da 1.0.

## Varredura prévia (desenvolvimento)

Em 2.506 textos já lidos:
- **nome repetido** (maiúscula e depois a mesma palavra em minúscula): 4 casos. Só "(Coturnix coturnix)" sofre a correção automática;
- **"NxN"**: 97 casos, entre placares, votações e medidas. Com espaços ("1 x 0"), os números já são protegidos. Colados ("1x0"), a troca passa sem aviso, e só acrescentar os espaços acusa falha;
- **"Deus os abençoe", "o Senhor as console"**: 3 casos, todos falsos alarmes;
- **"fizeram um minuto de silêncio"**: 1 caso; fica fora, pelo critério de entrada da fila.

## Mudanças

Desenvolvidas só no desenvolvimento, com teste vermelho antes da correção e no máximo duas tentativas para cada uma.

**T3, nome repetido.** Vale para a maiúscula seguida da mesma palavra em minúscula:
- **depois de parêntese ou colchete aberto no meio da frase:** o contexto passa a ser o que vem antes do parêntese. Em português, o parêntese no meio da frase começa em minúscula, então a maiúscula marca um nome. Nenhum sinal;
- **no começo da frase:** se a palavra tem quatro letras ou mais e não é de classe fechada, o sinal continua, mas como **sugestão**, sem correção automática. "Gallus gallus é a espécie" e "Casa casa nova" têm a mesma forma, e só quem escreveu sabe.

"Mas mas o barco saiu" continua sendo erro com correção automática. Perda aceita: "Casa casa nova" deixa de ser corrigido sozinho.

**T4, números colados por "x".** Em "1x0", "6x1", "10x15 cm" e "2×2", cada lado passa a ser lido como número (ou quantidade, se houver unidade), como já ocorre em "1 x 0". Assim a troca é detectada, e "1x0", "1 x 0" e "1 a 0" são equivalentes. Fica fora o hexadecimal com letra ("0x1F").

**T5, nome divino e clítico.** Um "os"/"as" logo depois de "Deus", "Senhor", "Senhora", "Jesus" ou "Cristo", com maiúscula, é o pronome quando a palavra seguinte termina em -e ou -a e não tem sufixo nominal ("Deus os abençoe", "o Senhor as proteja"). Perda aceita: um erro de plural nessa posição exata.

## Critérios no desenvolvimento

- **Erros injetados:** nenhum tipo cai em nenhum corpus.
- **Sinais em texto publicado:** somem só os visados; leio e reporto qualquer outro que mude.
- **Correção automática:** nenhum nome repetido é cortado.
- **Números colados:** toda troca é detectada e nenhum acréscimo de espaço acusa falha.
- **Suíte e R9:** a suíte passa, e o R9 não perde linha.

## Conferência (T6): uma vez, código congelado contra o novo

Roda depois de T3, T4 e T5 commitados, com o código novo fixado numa worktree. **Nenhum ajuste depois dela.**

1. **Erros injetados** (semente 18): nenhum tipo cai.
2. **Sinais em texto publicado:** leio cada sinal dos dois códigos. O novo não perde deslize real que o congelado pega, e os falsos alarmes não aumentam.
3. **Gênero e planner:** sem mudança esperada; reporto as contagens.
4. **R9** nos quatro conjuntos: nenhuma linha perdida em relação ao congelado.
5. **T3 em `species`:** nenhum nome científico é cortado pela correção automática. Reporto quantos o congelado corta.
6. **T4 em `football`** (e onde mais houver): toda troca de número colado é detectada, e nenhum acréscimo de espaço acusa falha.
7. **T5:** reporto se o conjunto tem o caso; se não tiver, fica conferido só no desenvolvimento.

## Parada

Depois da conferência, a rodada fecha. A tag e a pre-release dependem da confirmação do mantenedor, e a v0.24 não abre sozinha.

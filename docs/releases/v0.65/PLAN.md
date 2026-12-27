# Plano da v0.65: "esta sendo feito", "mais ele não veio", "tem haver com"

Aberta em 27/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O defeito

O item N31 da fila. Escrevi 86 frases inventadas com erros comuns de quem escreve em português. O programa apontava 9. Os que mais passavam são palavras que existem, postas no lugar de outra parecida, e o plural que se perde entre o sujeito e o verbo. Um corretor ortográfico também não os vê.

## A mudança

Tudo é **sugestão**: nada muda sozinho. As regras ficam em `voznativa/mixups.py`.

| Regra | Exemplo | Sugere |
|---|---|---|
| `esta_estar` | "o projeto esta sendo feito" | "está" |
| `mais_mas` | "chamei, mais ele não veio" | "mas" |
| `e_is` | "isso não e verdade" | "é" |
| `a_ver` | "não tem nada haver com isso" | "a ver" |
| `tras_traz` | "o relatório trás resultados", "por traz da casa" | "traz", "trás" |
| `fixed_expression` | "derrepente", "concerteza", "apartir de", "afim de fazer", "encima da mesa", "interviu" | "de repente", "com certeza", "a partir", "a fim", "em cima", "interveio" |
| `participle_number` | "foram vendido", "foi realizada duas reuniões" | "vendidos", "foram realizadas" |
| `verb_agreement` | "os documentos está" | "estão" |
| `plural_accent`, que já existia | "os membros da equipe tem", "Estudos tem" | "têm" |

Em texto com a grafia antiga por perto, `fixed_expression` e `tras_traz` se calam: "afim de ver" e "olhou para traz" eram a escrita da época.

## Desenvolvimento

18.384 parágrafos de livros, cursos, notícias e guias dos projetos Wikimedia, de artigos e de páginas de conversa. As regras apontam cerca de 3.200 trechos. Li até 55 de cada tipo, sorteados.

Os alarmes falsos viraram exceção e caso de teste: "são devido à chuva", "como todas as vilas possui", "os segredos de quem tem barco", "tenho mais o que fazer", nomes no plural ("Neves tem dois filhos").

**Nos 6.928 textos publicados que o projeto já leu**, as regras apontavam 37 trechos. Li todos. Três estavam errados: "Grandes coisas tem feito o Senhor", "as mesmas quimeras tinha" e "ramos são delicado lavor". Oito eram a grafia antiga, e saíram com a regra acima.

**Quanto as regras veem.** Pus um descuido por vez em textos publicados corretos (`reach`):

| Regra | Vê |
|---|---|
| `esta_estar` | 108 de 150 |
| `mais_mas` | 135 de 150 |
| `e_is` | 61 de 150 |
| `a_ver` | 32 de 36 |
| `tras_traz` | 46 de 53 |
| `fixed_expression` | 145 de 150 |
| `participle_number` | 145 de 150 |
| `verb_agreement` | 25 de 150 |
| `plural_accent` | 41 de 150 (30 na v0.64) |

`verb_agreement` e `plural_accent` veem pouco de propósito: acusam quando o sujeito está junto do verbo ou a poucas palavras claras dele. "É" e "era" ficam de fora: em "os livros é que faltam", a frase está certa.

## Conferência

Depois deste commit, `v065_mixups.py` procura os padrões em partes da Wikipédia de 01/12/2026 que nenhuma rodada leu para estas regras: artigos e páginas de conversa. Ficam de fora as páginas de conversa das duas conferências da v0.64. `sample` sorteia, um por página, até 40 achados de cada tipo e fonte. Leio todos.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`).
2. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação.
3. Achado da versão anterior que some sem outro no lugar: **zero**.
4. Tempo do `diagnose`: no máximo **5%** a mais, na mediana de seis medidas, três em cada ordem.
5. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Um achado é errado quando a frase estava certa ou quando a forma oferecida não serve ali. Trecho em outra língua ou citado conta como errado se a regra o acusa e a frase estava certa na língua dela.

## O que isso não prova

- Quem lê os achados é quem escreveu as regras.
- O alcance foi medido com descuidos que eu mesmo pus, nos mesmos padrões das regras.
- Páginas de conversa têm mais descuido que um texto acadêmico: a parte de achados certos lá pode ser maior que numa tese.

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

## Primeira conferência: reprovou

13.255 parágrafos novos. Li 470 achados.

| tipo | errados | lidos | limite 10% |
|---|---|---|---|
| `esta_estar` | 8 | 65 | **falhou (12%)** |
| `mais_mas` | 1 | 52 | passou |
| `e_is` | 1 | 12 | passou |
| `a_ver` | 0 | 43 | passou |
| `tras_traz` | 1 | 28 | passou |
| `fixed_expression` | 3 | 80 | passou |
| `participle_number` | 4 | 80 | passou |
| `verb_agreement` | 3 | 45 | passou |
| `plural_accent` | 7 | 65 | **falhou (11%)** |

O critério 2 também falhou: fora de citação, quatro formas faziam o `compare` reprovar. Nenhum achado da versão anterior sumiu.

As causas:

- **"Esta" que é mesmo "esta".** "Em situações como esta em que", "mais longas do que esta na nossa língua", "ESTA aprovado", uma sigla. Viraram exceção. Em "você pode esta enviando", a forma é "estar", e agora é ela que a regra oferece.
- **Sobrenomes no começo da frase.** "Wells tem", "Marcos tem", "Morales tem": o final em "s" parecia plural. Sem artigo antes, a regra agora só acusa substantivos que são claramente comuns ("alunos", "pesquisas", "organizações").
- **O `compare`.** "Ocasionados por", "gerados por" e "decorrentes de" não contavam como causa; só o singular contava. "2009..concerteza" era lido como caminho de arquivo: ali a regra acusa sem oferecer a forma.
- "São fachada", "eram espada e poesia" e "Por Encima de Todo", em espanhol, também viraram exceção. Em "estão aguardado outra avaliação", a forma oferecida agora é "aguardando".

### Segunda tentativa

Os mesmos critérios para todos os tipos, com os textos de `--split second`. Congelada neste commit, antes da coleta. O tipo que passar do limite de novo sai.

## Resultado da segunda tentativa: oito tipos passaram, um saiu

13.285 parágrafos novos. Li 459 achados.

| tipo | errados | lidos | limite 10% |
|---|---|---|---|
| `esta_estar` | 5 | 69 | passou |
| `mais_mas` | 1 | 49 | passou |
| `e_is` | 1 | 14 | passou |
| `a_ver` | 0 | 40 | passou |
| `tras_traz` | 0 | 25 | passou |
| `fixed_expression` | 1 | 80 | passou |
| `verb_agreement` | 3 | 45 | passou |
| `plural_accent` | 0 | 57 | passou |
| **total dos oito** | **11** | **379** | 97% certos |
| `participle_number` | 10 | 80 | **falhou (12,5%): saiu do programa** |

`participle_number` acusava substantivos ("18,7% eram calçado", "as notas são sobrevida"), e a forma oferecida não servia em "estão tentado ajudar" ("tentando") nem em "sejam alterada a lista" ("seja"). Volta à fila como item próprio.

Nenhum achado da versão anterior sumiu (critério 3).

**O critério 2 falhou de novo.** Em cerca de 1.670 formas aplicadas, cinco faziam o `compare` reprovar fora de citação. Em todas, ele tomava por nome uma palavra com maiúscula: "*Apartir do dia", colada à marca de lista; "São Paulo e Derrepente"; "Tô Afim de Saber", um título. Duas correções:

- o `compare` reconhece a marca de lista sem espaço ("*Apartir");
- numa palavra com maiúscula fora do começo da frase, a regra acusa sem oferecer a forma.

### Terceira medida, só do critério 2

O critério 2 não depende de leitura: aplica-se cada forma e o `compare` responde. Por isso ele pode ser medido de novo em textos que estas regras nunca viram: as duas conferências da v0.64, que ficaram de fora das coletas desta versão. Congelada neste commit, antes de rodar. O limite é o mesmo: **zero** fora de citação. Se falhar, a v0.65 fecha sem versão.

**Ampliada, pela razão dita aqui.** Aquelas duas coletas deram zero falhas, mas só 160 formas. Com cinco falhas em 1.670, 160 formas dariam menos de uma: o zero ali não prova nada. A medida que decide usa textos novos e em número maior: os artigos de número até 2.880.804 e as páginas de projeto da Wikipédia (debates de eliminação e a esplanada), que nenhuma rodada leu para estas regras. Mesmo limite, mesma consequência. Escrito antes da coleta (`v065_mixups.py collect --split third`).

### Resultado da terceira medida: passou

17.663 parágrafos novos, 2.983 formas aplicadas. O `compare` reprovou 28, todas dentro de citação. Nas duas coletas da v0.64, 160 formas, também nenhuma fora de citação.

| critério | limite | resultado |
|---|---|---|
| 1. achados errados, por tipo | 10% | o pior dos oito tem 7% |
| 2. forma oferecida que faz o `compare` reprovar, fora de citação | zero | cinco na segunda conferência; **zero em 2.983** depois da correção, em textos novos |
| 3. achado da versão anterior que some | zero | zero |
| 4. tempo do `diagnose` | +5% | +1,5% (mediana de seis medidas) |
| 5. suíte inteira; nada corrigido sozinho | — | passa |

## O que isso não prova

- Quem lê os achados é quem escreveu as regras.
- O alcance foi medido com descuidos que eu mesmo pus, nos mesmos padrões das regras.
- Páginas de conversa têm mais descuido que um texto acadêmico: a parte de achados certos lá pode ser maior que numa tese.

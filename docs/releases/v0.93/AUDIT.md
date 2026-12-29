# Auditoria da v0.93

## O que muda

Em artigos científicos, o `diagnose` se cala em mais casos em que o texto está certo:

| Caso | Exemplo que não recebe mais aviso |
|---|---|
| fala de entrevistado, com a marca de quem falou | "Os barco pequeno vira fácil" (Jandira) |
| livro antigo entre aspas | "a pouca satisfactoria relação do numero de barcos" |
| "as" que é pronome | O vento junta as folhas secas e as dispersa a cada manhã. |
| sujeito antes de "entre eles" | As diferenças entre eles serão sempre ressaltadas pelo jornal. |
| sigla explicada em duas línguas | "Directory of" e "Diretório of Open Access Journals (DOAJ)" |

A fala de entrevistado só é reconhecida dentro de um texto longo; a frase sozinha ainda recebe aviso. Fora desses casos, "O vento levou as folha para o canal" e "No fim do ano, eles serão ressaltadas pelo jornal" continuam com aviso.

"Devido as medidas deste canal serem qualitativas" agora recebe só sugestão, porque com um verbo adiante quem decide é a pessoa.

## Resultado

**O limite de 8% em artigos científicos reprovou duas vezes.**

| Leitura | v0.92 | v0.93 |
|---|---|---|
| primeira, 180 artigos | 338 avisos | 50 falsos de 335 (14,9%) |
| segunda, outros 180, depois das correções | 43 falsos de 249 (17,3%) | 33 falsos de 238 (13,9%) |

**Em texto que ninguém revisou, o programa erra muito menos por aviso:** 4 falsos em 300 lidos (1,3%), sorteados de 7.837 avisos em 40.000 parágrafos de fórum. É assim porque ali há muito mais descuido de verdade.

As contagens estão no [plano](PLAN.md#conferência).

## Também nesta versão

[Em que textos o programa foi medido](../../evaluation/CORPORA.md): cada conjunto, com licença, tamanho e o que falta.

## Limites

- Num artigo já revisado, um aviso em sete está errado. Confira cada um antes de mudar o texto.
- O fórum é um só tipo de escrita, e parte das regras foi feita olhando para ele.
- Fui só eu que li.

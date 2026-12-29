# Plano da v0.87: os descuidos comuns que o `diagnose` não apontava

Aberta em 29/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O problema

Plantei um descuido por vez em frases publicadas, até 60 de cada tipo, e contei quantos o programa apontava. Vários dos mais comuns em redação de aluno passavam quase sempre: "tornou se" (1 de 60), "existe problemas" (11 de 60), "as vezes, a noite" (14 de 54), "mais" no lugar de "mas" (15 de 60).

## O que muda

| No texto | Sugestão | Tipo |
|---|---|---|
| A cidade **tornou se** famosa. | tornou-se | `clitic_hyphen`, novo |
| Não **existe** provas. **Falta** fontes. | existem, faltam | `verb_first`, forma nova |
| Fui lá ontem **a** tarde. Estou **a** disposição. | à | `lost_crase`, forma nova |
| As bases foram **feita** por ele. | feitas | `participle_number`, forma nova |
| Em 1991 eles **foi** embora. | foram | `verb_agreement`, forma nova |
| O vilarejo **esta** em festa. | está | `esta_estar`, forma nova |
| O problema **e** que ele não veio. | é | `e_is`, forma nova |
| Os outros **tem** razão. | têm | `plural_accent`, forma nova |
| O filme é bom, **mais** acabou cedo. | mas | `mais_mas`, forma nova |
| **Porque** eu não posso entrar? | por que | `why_form`, forma nova |
| Pão **envez** de bolo. | em vez | `fixed_expression`, forma nova |
| O **proceço** foi longo. | processo | `misspelling`, palavras novas |
| Não **esqueça-se** de votar. | se esqueça | `pronoun_place`, verbos novos |

Tudo é sugestão. O programa se cala onde a frase pode estar certa: "ele pode se tornar médico", "perguntou se ela vinha", "para eles é difícil", "aprovou a medida que proíbe o fumo", "existe noutras línguas".

As regras foram ajustadas em 99 mil textos já conhecidos. Em outros 95 mil, deram 113 avisos novos.

## Conferência

`scripts/experiments/v087_everyday.py collect --split conf` colhe parágrafos em um terço das páginas dos arquivos da Wikipédia de 01/12/2026, artigos e conversas. As próprias regras escolhem os parágrafos, mais um em cada 300 ao acaso. Fica de fora toda página de que alguma rodada anterior guardou trecho.

Leio até **30** achados de cada tipo e fonte, um por página, e só o que a v0.86 não dizia.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos. Caso duvidoso conta como errado.
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos, e a página das regras diz que a medida é pequena.
3. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação, em pelo menos 1.000 formas.
4. Achado da v0.86 que some sem outro no lugar: **zero**.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.86.
6. Descuidos plantados com outra semente (870): o total apontado sobe, e nenhum tipo cai mais de 3 casos.
7. A suíte inteira passa, e nada passa a ser corrigido sozinho.

## Resultado da primeira conferência: oito tipos passaram, quatro falharam

475 parágrafos novos: quase todas as páginas em que as regras acham algo já tinham dado trecho a uma rodada anterior. Li 237 achados.

| Tipo | Errados | |
|---|---|---|
| "tornou se" | 2 de 42 | 5% |
| "ontem a tarde", "a disposição" | 1 de 60 | 2% |
| "o vilarejo esta em festa" | 0 de 14 | 0% |
| palavras como "proceço" | 0 de 14 | 0% |
| "as bases foram feita" | 1 de 10 | 10% |
| "os outros tem" | 0 de 10 | 0% |
| "envez", "porenquanto" | 0 de 1 | medida pequena |
| **"não existe provas"** | **7 de 60** | **12%** |
| **"o problema e que"** | **7 de 8** | |
| **", mais acabou cedo"** | **6 de 15** | **40%** |
| **"em 1991 eles foi"** | **1 de 3** | |

"Porque eu não posso entrar?" não apareceu nenhuma vez: não foi medido aqui.

**Causas.** Depois de "existe" vinha nome próprio ("já existe Acadêmicos de Niterói") ou verbo ("só falta termos o açúcar"). "Negou o fato e que…" soma duas ideias, não afirma nada. Em ", mais preciso", "mais" é quantidade mesmo. Em "mesmo você citando elas não é possível", "elas" não é o sujeito.

**O que mudei.** O nome próprio e o verbo ficam de fora. "O problema e que" só vale no começo da oração. De ", mais" saíram as palavras que também completam uma comparação. O pronome depois de gerúndio não conta como sujeito.

## Segunda conferência

Mesmo método, em outro terço das páginas (`--split second`), para os quatro tipos que falharam. Os limites são os mesmos. O tipo que falhar de novo sai desta versão.

## Resultado da segunda conferência: um tipo passou, três saíram

482 parágrafos novos. Li os 86 achados dos quatro tipos.

| Tipo | Errados | |
|---|---|---|
| "não existe provas" | 0 de 60 | **passa** |
| "o problema e que", "isso e muito" | 1 de 6 | sai: tipo pequeno precisa de todos certos |
| ", mais acabou cedo" | 2 de 16 | sai: 12% |
| "em 1991 eles foi" | 3 de 4 | sai: "ELAS" era uma sigla, e "Eu, Tu, Eles" é um filme |

## Os outros critérios

| critério | medido |
|---|---|
| 3. forma que o `compare` reprova, fora de citação | **nenhuma** em 3.259 |
| 4. achado da v0.86 que some | nenhum |
| 5. tempo do `diagnose` | igual: 1,75 s e 1,74 s em 400 textos |
| 6. descuidos plantados, semente nova | de 754 para **861** de 1.379; nenhum tipo caiu |
| 7. suíte inteira | passa |

**Quatro formas reprovavam** antes de um conserto: dois "PORQUE" em maiúsculas e dois trechos que o `compare` lê como comando. Agora o `compare` lê toda forma nova antes de ela ser oferecida, e nesses casos o aviso sai sem forma. As 20 reprovações que restam estão dentro de citação, que ninguém deve corrigir.

**"Porque eu não posso entrar?"** não apareceu nas conferências. Li 30 achados em textos que o projeto já conhecia: 30 certos. É uma medida mais fraca que a dos outros.

## O que isso não prova

- Os textos são da Wikipédia. Redação de aluno pode ter outros descuidos.
- Eu leio sozinho, sabendo qual regra apontou.
- O descuido plantado é mais regular que o de verdade.

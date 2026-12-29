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

## O que isso não prova

- Os textos são da Wikipédia. Redação de aluno pode ter outros descuidos.
- Eu leio sozinho, sabendo qual regra apontou.
- O descuido plantado é mais regular que o de verdade.

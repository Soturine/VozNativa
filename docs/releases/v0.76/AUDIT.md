# Auditoria da v0.76

Esta versão não traz regra nova, e dois avisos ficam mais fracos. Ela conta de novo quantos avisos do `diagnose` são falsos em textos que alguém já revisou e publicou, e corrige as causas.

## Resultado: a taxa ficou acima do limite

Li todos os 460 avisos que o programa deu em 1.079 textos inteiros (1.090.291 palavras), que ninguém tinha lido para o projeto. **58 eram falsos: 12,6%** (intervalo de 95%: 9,9% a 16,0%), ou 0,53 por 10 mil palavras. O limite do projeto é 8%.

A medida anterior, da [v0.71](../v0.71/AUDIT.md), era de 8,4%. Era otimista.

Das duas correções automáticas que apareceram, nenhuma estava errada.

## O que muda para quem usa

O programa deixa de avisar em casos como estes, que estavam certos:

| no texto | o aviso falso |
|---|---|
| "Fonte: jornal local [ja]" | pedia "já"; "[ja]" é o código do japonês |
| "tratou com respeito a decisão" | pedia "à" |
| "nos DE das outras regiões" | duas preposições seguidas |
| "uns aos outros melhor" | falta de plural |
| a letra de uma canção só de vogais | palavra repetida |
| refrão, passo de método, aviso no pé de cada página | frase repetida |

Um artigo longo que só cita "quasi" ou "cousa" deixa de ser tratado como texto antigo.

## Depois das correções

Relidos, os mesmos textos ficam com 13 dos 58 avisos falsos e perdem 1 dos 402 certos. **Isso não é medida**: as correções foram feitas olhando para eles.

## Segunda leitura: dois avisos viram nota

Li, em 870 textos novos, todos os avisos dos três tipos que tinham passado do limite de 10% e ainda ofereciam uma forma:

| | Falsos | |
|---|---|---|
| crase que falta ("devido a pandemia") | 0 de 14 | fica como sugestão |
| acento que falta ("noticia") | 9 de 60, ou 15% | **vira nota** |
| palavra repetida ("de de") | 6 de 31, ou 19% | **vira nota** |

A nota mostra o lugar, e a de acento ainda diz como a palavra se escreve. Ela não traz mais a forma pronta para aplicar.

## Limites

- **Nenhum documento do projeto afirma uma taxa abaixo de 12,6%.** O efeito das correções na taxa geral não foi medido em textos novos.
- Quem leu os avisos foi quem escreveu as regras.
- Textos publicados têm poucos descuidos. Num rascunho a conta é outra, e não foi feita.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

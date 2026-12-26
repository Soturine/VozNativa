# Auditoria da v0.40

Duas coisas entram: a regra de plural da v0.38, por decisão do mantenedor, e a leitura de grafia antiga no `compare`. Uma terceira reprovou num critério e ficou fora.

## O que muda para quem usa

| Situação | Antes | Agora |
|---|---|---|
| "a guia os abriga", "aos poucos coberto" | aviso de plural, errado | nada |
| "chegaram os livro" | aviso | aviso |
| a reescrita atualiza "pharmacia", "hontem", "Brazil" | reprovava: valor perdido, data nova, nome inventado | uma pergunta, com a lista das trocas |
| a reescrita põe acento em "ha remedio" numa carta antiga | nada era dito | a mesma pergunta |
| "Shiva" vira "Siva" | reprovava desde a v0.14, por um defeito | pergunta se é o mesmo nome |

Em texto de hoje nada muda: 760 reescritas guardadas dão o mesmo resultado, letra por letra.

## P1. Regra de plural: decisão, não resultado

A regra de `cf7188b` [reprovou na v0.38](../v0.38/AUDIT.md) por um aviso: manteve 214 dos 221 certos, e o critério pedia 215. O mantenedor a adotou sabendo disso. Ela some com 149 de 170 avisos falsos e nunca muda o texto. Nos dez conjuntos já lidos, o único efeito novo é um texto que deixou de ser mandado para edição por causa de um aviso falso.

## O1. Grafia antiga no `compare`: passou na primeira tentativa

Plano em `e156f0e`, código em `020c839`, rótulos em `0dc20b2`, nessa ordem. São 120 trechos de documentos não usados antes, metade do Project Gutenberg e metade do Wikisource, com a grafia atualizada por um modelo pequeno.

| Critério | Limite | Resultado |
|---|---|---|
| só a grafia mudou: fica só a pergunta | 80% | 48 de 54 (89%) |
| uma palavra virou outra: fica sem alerta | nenhum | 0 de 4 |
| trocas de grafia que aparecem na pergunta | 90% | 924 de 1.015 (91%) |
| pares citados que são a mesma palavra | 98% | 931 de 931 |
| erros plantados que continuam apontados | 95% | 173 de 174 |
| dez conjuntos já lidos (4.691 linhas) | nenhuma perda | nenhuma |

As listas de palavras saem de contagem, e não de memória: 313 livros antigos e a Wikipédia de hoje ([dados](../../../voznativa/data/period_words_pt_br.json)). O pacote cresce 750 KB antes de comprimir.

## O2. Engano de digitação em texto antigo: saiu

Dizer que "coronnel" é engano e "abrio" não. A primeira tentativa acusava demais no Wikisource (5,92 por mil palavras; o limite era 5). A segunda ficou em 2,7 e 3,5 e achou 72% dos erros plantados, mas acusou 10 de 712 grafias lidas, 1,4%, e o limite era 1%. Pelo menos quatro das dez são enganos da própria fonte, só que meu rótulo não separava isso. O critério vale como foi escrito. A decisão está abaixo.

## O3. Sessões reais: empate

Doze sessões (`haiku`), quatro pedidos sobre texto antigo inventado. Skill da v0.39, Skill de agora e sem Skill: 39 de 39 conferências em cada braço, e a Skill acionada em 8 de 8. **A instrução nova não mostrou ganho.** O que muda está no verificador, não no texto que o agente escreve.

## Correção de um registro anterior

A v0.39 dizia que a Skill foi pior numa carta de 1911. Estava errado: eu tomei "seos" e "abrio" por enganos, e eles aparecem em 14 e 51 livros da época. As duas versões erraram, e o leitor também. O registro da v0.39 foi corrigido, com data.

## Limites

- Troca de pessoa ("elles" por "elas") numa atualização de grafia não é apontada. Também não era antes.
- Consertar um engano num texto antigo ("uvvas" por "uvas") aparece na mesma pergunta. O texto da pergunta diz isso.
- Os livros são do século XIX, mais de Portugal do que do Brasil; grafia dos séculos XVI a XVIII quase não aparece nas listas.
- Parte da primeira execução do R9 foi descartada: mexi na pasta enquanto ela rodava. A medida publicada foi refeita do zero, numa pasta intocada.
- Quem escreveu a regra leu os pares: a avaliação é **exploratória**. Não houve revisão humana.

## Decisões que cabem ao mantenedor

| | Decisão | A favor | Contra | Recomendo |
|---|---|---|---|---|
| D2 | adotar o `compare` de `deadd4c` ([v0.39](../v0.39/PLAN_FAITHFUL.md#decisão-que-cabe-ao-mantenedor-d2)) | salva um terço das reescritas fiéis | reprovou o critério duas vezes | não por ora |
| D3 | adotar a busca de enganos em texto antigo de `f55b182` ([PLAN](PLAN.md#decisão-que-cabe-ao-mantenedor-d3)) | acha 72% dos erros, com 3 suspeitas por mil palavras; só lista | passou do limite num critério: 1,4% contra 1%; mais 380 KB de listas | adotar |

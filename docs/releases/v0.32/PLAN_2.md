# Segunda tentativa da v0.32 (T3)

Fixado em 25/12/2026, no mesmo commit do código e antes de abrir as fontes da segunda conferência. É a última tentativa que o mandato permite.

## A primeira tentativa foi reprovada

Metade `conf`, 196 correções automáticas do código congelado, lidas e registradas antes da medida ([rótulos](../../../evals/v032/LABELS.json)): 42 estragam um plural certo.

| Critério | Resultado | |
|---|---|---|
| 1. "fazer", plurais certos poupados (mínimo 85%) | 13 de 13 | cumprido |
| 2. "haver", poupados (mínimo 35%) | 6 de 29 (20,7%) | **reprovado** |
| 3. deslizes mantidos (mínimo 95%; "haver" 98%) | 153 de 154; "haver" 151 de 151 | cumprido |
| 4. correções que ainda estragam (máximo 8%) | 23 de 176 (13,1%) | **reprovado** |
| 5. nada novo | 0 | cumprido |

O sentido antigo de "haver" (obter, ter), que o primeiro plano deixou de fora, pesa mais que no desenvolvimento.

## O que muda

"Fazer" não muda. Em "haver" entra a ideia que funcionou em "fazer": **quem erra concorda com um plural** ("houveram atrasos"). Diante de um singular, o plural do verbo tem um sujeito, e "haver" quer dizer obter ou ter: "houveram vista da ilha", "as sociedades que deste hajam privilégio". Nesses casos nada é apontado. Palavras que não dizem o número do que vem depois ("cerca", "também", "nenhum", "em") continuam como antes, e "uma série de" também.

O auxiliar passa a cobrir mais formas: "hajam intervindo", "haviam alguns guardas caído", "houveram de partir", "hajam os ditos mestres de pagar".

Custo aceito: um deslize com singular ("não houveram a realização de entrevistas") deixa de ser apontado.

## Desenvolvimento

As duas metades da v0.32 passam a ser desenvolvimento: 392 correções lidas, 75 estragam plural certo.

| Regra | Plurais certos poupados | Deslizes mantidos | Ainda estragam |
|---|---|---|---|
| "fazer" | 33 de 33 | 14 de 17 | 0 de 14 |
| "haver" | 38 de 42 | 297 de 300 | 4 de 301 |
| soma | 71 de 75 (94,7%) | 311 de 317 (98,1%) | 4 de 315 (1,3%) |

A regra foi ajustada nestes textos, e por isso estes números não são estimativa do que vem.

## Conferência

O primeiro plano pedia dumps que não estavam aqui. São três fontes inteiras, nunca abertas:

- duas partes da Wikipédia de 01/12/2026, baixadas agora com o hash conferido (páginas 1 a 105.695 e 2.880.805 a 4.380.804);
- as páginas digitalizadas do Wikisource (domínio "Página"), que são a fonte de **texto antigo**. O dump já estava aqui, mas nenhuma rodada abriu esse domínio. Contei só o número de casos (192). Uma passagem que também exista como texto do domínio principal já lido é retirada antes da leitura.

O instrumento é `v032_impersonal.py collect --half second`, no mesmo commit. A leitura vem antes da medida, como no primeiro plano.

## Critérios

Os mesmos, uma vez, somando as três fontes, com o segundo mais alto porque o sentido antigo agora entra:

1. **"Fazer":** 85% ou mais dos plurais certos poupados.
2. **"Haver":** **60%** ou mais (era 35%).
3. **Deslizes:** 95% ou mais mantidos na soma, e 98% ou mais em "haver".
4. **Precisão:** no máximo 8% das correções que restam estragam um plural certo.
5. **Nada novo:** nenhuma correção nova e nenhum aviso novo.
6. **Conjuntos já lidos:** nenhum tipo de erro injetado cai em percepção; R9 sem linha perdida.

Se qualquer critério falhar, a mudança inteira sai, "fazer" incluído, e a rodada fecha sem versão.

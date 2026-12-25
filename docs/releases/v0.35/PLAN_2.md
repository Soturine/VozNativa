# Segunda tentativa da v0.35: a palavra repetida (T3)

Fixado em 25/12/2026, depois da primeira conferência e antes de abrir as fontes desta. O [plano da rodada](PLAN.md) previa uma conferência só; a segunda usa o limite de duas tentativas que vale para todas as rodadas, e só porque há fontes que ninguém abriu para esta regra. O aviso de "ter" cumpriu os critérios dele na primeira e não entra aqui: o código dele não muda.

## O que reprovou

O critério 7 pedia que nada mais mudasse. Em 1 de 46.435 parágrafos mudou: "Mas **à à partir** do século XVI" saía "à partir" e passou a sair "à **a** partir". A palavra repetida esperava uma pessoa, e a correção da crase agia sobre a segunda metade dela. O texto ficava pior que antes, e a repetição deixava de ser visível.

Fora da conferência, o mesmo defeito aparece em "Fazem fazem dois anos" (→ "Fazem faz") e nas outras correções automáticas de uma palavra.

## Mudança

Nenhuma outra correção automática toca uma palavra repetida que espera uma pessoa: ela vira sugestão, com o motivo na mensagem. Correções ao lado continuam iguais. Os testes novos falhavam antes.

## Conferência

O mesmo instrumento, com `collect --second` e `compare`, no mesmo commit. O código congelado continua `9cb0855`. Fontes que ninguém abriu para a palavra repetida:

- a primeira parte da Wikipédia de 01/12/2026, artigos e páginas de projeto;
- a metade `conf` dos livros do Project Gutenberg, reservada por hash na v0.34. São livros antigos, onde a repetição costuma ser do texto.

Não há o que ler: os critérios comparam as duas saídas.

## Critérios

Uma vez, nos dois registros:

1. nenhuma palavra repetida é corrigida sozinha, nem no diagnóstico nem pelo PROOFREAD;
2. toda repetição apontada antes continua apontada, e nenhuma nova aparece;
3. nenhuma correção automática toca uma palavra repetida;
4. fora da palavra repetida, nada muda, nem no que é apontado nem no que é corrigido;
5. conjuntos já lidos, para as duas mudanças: nenhum tipo de erro injetado deixa de ser apontado; R9 sem linha perdida.

Falhou um, a mudança sai, e a versão fica só com o aviso de "ter". Não há terceira tentativa.

# Auditoria da v0.58

Dois defeitos pequenos que apareciam o tempo todo: o programa cortava a frase no ponto de uma inicial, e fazia uma pergunta que nunca acertava.

## O que muda para quem usa

**A frase não acaba mais em "E."** Em "E. coli", "D. João", "O Estado de S. Paulo" e "Moura et al. (2016)", a frase continua. Antes ela era cortada ali, e a pessoa via trechos pela metade. Rótulo ainda fecha a frase: "vitamina C. A dose", "Apêndice L. Página 9".

**Menos pergunta à toa.** Num resumo, "as mesmas palavras trocaram de lado?" aparecia em mais de um terço dos textos. Bastava o resumo começar por "no sábado". Agora ela só aparece quando a troca é em volta do verbo ou de "antes" e "depois".

## Resultado

| em texto novo | 0.57 | 0.58 |
|---|---|---|
| frases que acabam numa letra solta | 7.068 | **1.459** |
| textos com a pergunta da troca de lado | 191 de 514 | **22 de 514** |

- Li 150 pontos em que a frase agora continua: um devia fechar.
- Li 100 perguntas que sumiram: nenhuma escondia uma troca.
- Nenhum texto passa a reprovar nem deixa de reprovar.

A primeira leitura dos pontos ficou na linha do limite, com três erros claros e um quarto duvidoso em 119. As causas foram corrigidas, e a parte foi refeita com textos novos ([PLAN](PLAN.md#segunda-leitura-dos-pontos-passou)).

## Limites

- Ainda sobram frases que acabam em letra solta, uma em cada cinco das de antes.
- Troca que o resumo faz longe do verbo não é mais perguntada por esta regra. Trocar pessoas entre si é assunto de outra rodada, a v0.60.
- Quem leu os pontos e as perguntas foi quem escreveu a regra.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

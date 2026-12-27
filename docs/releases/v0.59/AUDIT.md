# Auditoria da v0.59

Quando alguém pede um resumo, o `compare` perguntava pelo que o próprio pedido mandou cortar. Pergunta demais esconde a que importa.

## O que muda para quem usa

Num resumo ou numa mensagem curta, a página de comparação fica mais curta:

- a palavra que saiu junto com a frase dela, como "cerca de" ou "quase", não é mais pergunta;
- "Olá, pessoal" e "Atenciosamente" não contam como informação nova;
- o tamanho menor não é pergunta, porque foi o pedido;
- as frases que ficaram de fora vão para uma linha só.

O que reprova continua igual. O "não" que some é sempre perguntado. Sem corte pedido, nada muda.

## Resultado

| | 0.58 | 0.59 |
|---|---|---|
| pontos da página, na metade dos textos | 6 | **4** |
| palavras da página, na metade dos textos | 466 | **400** |
| textos entregues que reprovam, nas mesmas 100 tarefas | 14 de 91 | 10 de 92 |

- Li 100 das 533 perguntas que sumiram. Todas eram de um trecho cortado ou de um cumprimento.
- De 1.572 palavras tiradas de propósito, a versão nova ainda pergunta por 1.543.
- O `compare` gasta 17% menos tempo.

A linha dos textos que reprovam compara sessões da 0.56 com sessões da 0.59. A diferença é pequena e pode ser acaso.

## Limites

- Um resumo que esquece o principal não é erro para o programa. Ele mostra o que ficou de fora, e quem pediu decide.
- Em 29 das 1.572 palavras tiradas de propósito, a pergunta sumiu.
- Quem leu as perguntas foi quem escreveu a regra.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

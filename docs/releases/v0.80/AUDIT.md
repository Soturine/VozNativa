# Auditoria da v0.80

## O problema

Um resumo troca palavras e corta frases. O `compare` contava quantos "não", "pode" e "deve" havia de cada lado e, quando a conta não fechava, **reprovava**. Em 408 de 773 resumos certos o resultado era "reprovado", e em 136 deles só por essa conta. O agente, mandado consertar, reescrevia o texto quase inteiro, cada vez mais perto do original.

## O que muda

Num pedido de corte (`--omission-allowed`), a palavra que a conta não coloca vira **pergunta**, com a frase de cada lado: "Se uma afirma e a outra nega, conserte. Se dizem o mesmo com outras palavras, não mexa".

Continua reprovando a frase igual à do original só com o "não" a mais ou a menos, e tudo o que outra regra mostra. Sem pedido de corte, nada muda.

## Resultado

O mesmo agente (Sonnet) recebeu os mesmos rascunhos com a página antiga e com a nova, em 240 textos que ninguém tinha usado:

| | Antes | Agora |
|---|---|---|
| afirmação virada ao contrário que ele conserta | 103 de 104 | 103 de 104 |
| frases que ele muda em 136 resumos que já estavam certos | 804 | 381 |

**Foi a segunda conferência.** A primeira reprovou: 96 de 100 consertadas, contra 100 da página antiga, quando o limite era 2 a menos. Lendo as respostas, vi que três das quatro não eram erro, porque a conta só olhava se a frase tinha saído do texto. Não mudei o resultado: escrevi uma medida melhor, congelei e rodei em textos novos, com o aviso de que não haveria terceira. Os números das duas estão no [plano](PLAN.md).

## Limites

- **Quem usa o `compare` sem agente** e só olha o código de saída recebe agora 2 (conferir) em parte dos casos em que recebia 1 (reprovado). A tabela do README diz que a v0.52 reprovava 82 de 95 afirmações viradas; desde a v0.80, parte delas é pergunta. Dos 389 resumos com uma afirmação virada desta conferência, 103 passaram de reprovado a pergunta, e nenhum a aprovado.
- O agente da medida é um só modelo, sem as ferramentas de uma sessão de verdade.
- Quem leu as respostas foi quem escreveu a regra, sem saber de que página vinham.
- Ainda reprovam 273 de 773 resumos certos, por outras causas.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

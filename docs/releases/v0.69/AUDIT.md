# Auditoria da v0.69

"A policia fechou a rua", "voce", "votacao", "excessão": o `diagnose` não dizia nada. São os descuidos mais comuns que achei em texto de gente.

## O que muda para quem usa

| no texto | sugestão |
|---|---|
| A **policia** fechou a rua. | polícia |
| Ontem **voce** saiu cedo de casa. | você |
| A **votacao** acabou cedo ontem. | votação |
| Foi uma **excessão** à regra. | exceção |
| Ele conseguiu a vaga **atravez** do amigo. | através |

Nada muda sozinho: são sugestões, e quem escreve decide.

A regra só fala em **texto corrido em português de hoje**. Ela se cala em título, item de lista, campo de ficha, citação, trecho com data até 1939 e ao lado de palavra de outra língua.

## Resultado

Li 333 achados em páginas que ninguém tinha lido para estas regras: **323 certos** ([PLAN](PLAN.md#resultado-os-dois-tipos-passaram)).

| | Errados | |
|---|---|---|
| falta de acento | 5 de 200 | 2,5% |
| erro de grafia | 5 de 133 | 3,8% |

É a terceira tentativa. As duas primeiras, na [v0.67](https://github.com/Soturine/VozNativa/blob/evolution/v0.67/docs/releases/v0.67/PLAN.md), erraram 7%, acima do limite de 5%, e não saíram. O que resolveu foi exigir texto corrido, sem aumentar as listas de exceções.

As 3.162 formas sugeridas foram aplicadas, uma por vez. O `compare` reprovou quatro, todas dentro de citação, onde a palavra não deve mudar.

## Limites

- **O programa continua sem ser corretor ortográfico.** Ele vê as palavras das suas listas. De 150 acentos tirados de propósito em textos corretos, viu 106; de 150 erros de grafia, 91.
- Palavra que também existe sem o acento ("esta", "pais", "secretaria") não é vista por estas regras.
- Em lista, título e citação a regra se cala, mesmo quando falta o acento.
- Quem leu os achados foi quem escreveu as regras.
- Os textos são da Wikipédia, artigos e páginas de conversa. Redação de escola, e-mail e rede social não foram medidos.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

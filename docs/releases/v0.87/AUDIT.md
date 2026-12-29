# Auditoria da v0.87

## O que muda

O `diagnose` passa a apontar descuidos que são comuns em redação de aluno e que ele deixava passar:

| No texto | Sugestão |
|---|---|
| A cidade **tornou se** famosa. | tornou-se |
| Não **existe** provas. **Falta** fontes. | existem, faltam |
| Fui lá ontem **a** tarde. Estou **a** disposição. | à |
| As bases foram **feita** por ele. | feitas |
| O vilarejo **esta** em festa. | está |
| Os outros **tem** razão. | têm |
| **Porque** eu não posso entrar? | Por que |
| Pão **envez** de bolo. | em vez |
| O **proceço** foi longo. | processo |
| Não **esqueça-se** de votar. | se esqueça |

Tudo é sugestão. Nada disso é corrigido sozinho.

## Resultado

- **Em texto novo:** 207 achados certos de 211 lidos, nos tipos que ficaram.
- **Descuidos plantados** em frases publicadas: o programa aponta 861 de 1.379. Apontava 754.
- **Em texto revisado:** 113 avisos novos em 95 mil textos já conhecidos, antes dos últimos consertos.
- **Tempo:** o mesmo.

## O que saiu

Três regras reprovaram duas vezes e não estão nesta versão: "em 1991 eles foi", "o problema e que" e ", mais acabou cedo". Os números estão no [plano](PLAN.md).

## Limites

- **O programa ainda deixa passar 518 dos 1.379 descuidos plantados.** Os piores: "e" no lugar de "é", o plural perdido no adjetivo ("as casas bonita"), seção por sessão e a vírgula entre sujeito e verbo.
- "Tornou se" aparece em 14 de 60. Só entram os verbos que não deixam dúvida, porque "pode se perder" e "perguntou se ela vinha" estão certos.
- Os textos são da Wikipédia, e fui só eu que li.

# Auditoria da v0.107

## O que muda

- A Skill manda pôr dúvida e sugestão em comentários da cópia do Word, não só na resposta.
- Ela também atende a quem pede só comentários, no Word ou no PDF: "deixa uns comentários no arquivo pra ela?".
- `docx apply` sem comentários termina com um lembrete para o agente, `before_you_answer`. Com `--overwrite`, a cópia pode ser refeita; o original nunca é gravado.
- **Defeito corrigido no `compare`:** se a frase seguinte começava com número, como o título "3 As feiras", a qualidade "duas vezes por semana" era dada como tirada e posta de volta, numa frase que ninguém tocou.

## Resultado

Sete sessões do agente com um relatório inventado, que tem seis erros claros e seis pontos que pedem pergunta:

| | Resultado |
|---|---|
| três pedidos de revisão: erros corrigidos | 18 de 18 |
| três pedidos de revisão: dúvidas da resposta que estão também na cópia | 14 de 16 (na v0.106, 2 de 6) |
| três pedidos de comentário: comentários por cópia | 12, 13 e 13, com o texto intacto |
| um pedido de comentário, antes da mudança na descrição da Skill | **reprovou**: a Skill não foi acionada |

## Limites

- Um documento só, inventado e curto. Sete sessões não medem taxa.
- Se a dúvida é boa, só uma pessoa diz.

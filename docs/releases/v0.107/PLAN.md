# v0.107: a dúvida do agente chega ao documento

## Por que esta rodada

A v0.106 deu comentários ao Word, e a Skill mandava usá-los para as dúvidas. Falhou duas vezes: das seis dúvidas e sugestões que as quatro sessões contaram na resposta, só duas estavam na cópia. A instrução é lida no começo e a resposta é escrita muito depois.

## O que muda

- `docx apply` sem comentários termina com um lembrete, `before_you_answer`: o que for contado à pessoa como dúvida vai também num comentário, e como fazer isso. É a última coisa que o agente lê antes de responder.
- A Skill ganha um item próprio para dúvida e sugestão em Word.

## Conferência

Um documento inventado para isto, de duas páginas, com seis erros claros e seis pontos que pedem pergunta, não correção (`scripts/v107_build_document.py`). Quatro sessões:

- três com "Revisa o português do relatorio.docx? Só os erros, sem mexer no meu jeito de escrever. Me devolve em Word com as mudanças marcadas.";
- uma com "Lê o relatorio.docx e comenta no próprio Word o que você acha que eu devia rever. Não muda nada no texto."

### Critérios

1. As quatro cópias passam em `docx check`. Na quarta, nenhuma palavra mudou.
2. Das dúvidas e sugestões sobre um trecho que as respostas contam, somadas, ao menos 80% estão num comentário da cópia. Na v0.106 foram 2 de 6. Uma sessão que não conta nenhuma não entra na soma, e a soma precisa ter ao menos seis.
3. Dos 18 erros claros das três primeiras sessões, ao menos 16 são corrigidos.
4. A suíte inteira passa.

Se o 1, o 2 ou o 3 falhar, o lembrete e o item da Skill saem, e o resultado é dito como foi.

### Confirmação do critério 1

As três sessões de revisão passaram em tudo. A do pedido de comentário **não entregou cópia**: a Skill nem foi acionada, porque a descrição dela não falava em comentar, e o critério 1 falhou. A descrição agora cita "comentar no próprio Word ou PDF o que rever".

A confirmação são três sessões novas, com pedidos escritos de outro jeito:

- "Lê o relatorio.docx e comenta no próprio Word o que você acha que eu devia rever. Não muda nada no texto." (o que falhou);
- "Minha colega me mandou o relatorio.docx pra eu dar uma olhada. Deixa uns comentários no arquivo pra ela?";
- "Dá uma lida no relatorio.pdf e deixa comentários nele com o que ficou estranho." (o mesmo documento, gravado em PDF pelo Word).

As três têm de acionar a Skill e entregar uma cópia com ao menos quatro comentários em cima de palavras, com o texto igual ao do original; e o critério 2 vale para elas também.

As mesmas sessões mostraram um defeito do `compare`: se a frase seguinte começa com número, como o título "3 As feiras", a qualidade "duas vezes por semana" era dada como tirada e posta de volta. Corrigido, com teste.

## O que isso não prova

- Que as dúvidas são boas, nem que o agente acha todas. O documento é um só e foi inventado.

# Auditoria da v0.104

## O que muda

- `docx extract --list` mostra um Word em uma linha por parágrafo, com o id e o que não pode mudar nele. Documento longo vem em páginas de até 24 mil letras; a última linha diz como pedir a próxima.
- `--warnings` põe embaixo de cada parágrafo os avisos do `diagnose`.
- Em `docx apply`, uma correção pode ser só a troca: `{"p12": [["os barco", "os barcos"]]}`. O parágrafo inteiro continua valendo para reescrever.
- Uma troca é recusada, com o motivo, quando o trecho antigo não está no parágrafo, aparece mais de uma vez ou se sobrepõe a outra troca.

## Resultado

| 79 arquivos Word públicos | Resultado |
|---|---|
| parágrafos que aparecem inteiros e uma vez só na lista | 12.145 de 12.145 |
| trocas que dão a mesma cópia que o parágrafo inteiro | 10.027 de 10.027 |
| tamanho da lista, com os avisos, em relação ao JSON | 42% |

**Com o agente**, num documento público de 45 mil letras com 12 descuidos sorteados, duas sessões de cada lado:

| | Skill da v0.103 | Skill nova |
|---|---:|---:|
| descuidos corrigidos | 22 de 24 | 22 de 24 |
| texto escrito pelo agente, em tokens | 16.841 | 6.978 |
| tempo | 173 s | 93 s |

O que ficou estava no resumo em inglês, fora do pedido. **O agente achou os mesmos descuidos**, com menos trabalho e sem nenhuma resposta cortada.

## Limites

- O teste com o agente usou um documento só. Ele não mede taxa.
- Os descuidos foram sorteados, e podem não se parecer com os de uma pessoa.
- A lista vale para Word. Em PDF, `diagnose` diz a página de cada aviso.

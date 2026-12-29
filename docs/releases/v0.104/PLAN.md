# v0.104: revisar um Word longo sem ler nem escrever demais

## Por que esta rodada

Um capítulo de 45 mil letras vira de 80 a 216 mil letras no JSON de `docx extract`. Os programas que rodam agentes costumam cortar respostas longas, e então parte do texto não é lida. Na hora de corrigir, uma palavra errada obriga o agente a escrever de novo o parágrafo inteiro, o que custa tempo e pode mudar o que ninguém pediu.

## O que muda

| Antes | Agora |
|---|---|
| só o JSON, com formato, códigos e contagens | `docx extract --list`: uma linha por parágrafo, em páginas de até 24 mil letras |
| os avisos vinham em outro JSON | `--warnings` põe cada aviso embaixo do seu parágrafo |
| `{"p12": "parágrafo inteiro já corrigido"}` | também `{"p12": [["os barco", "os barcos"]]}` |

Uma troca é recusada quando o trecho antigo não aparece no parágrafo, aparece mais de uma vez ou se sobrepõe a outra troca. O erro diz qual foi o caso.

## Conferência

1. **Nada se perde na lista.** Nos 79 arquivos Word públicos da v0.99 e da v0.101, juntando as páginas, cada parágrafo com texto aparece uma vez, inteiro.
2. **Troca é o mesmo que texto inteiro.** Em cada parágrafo aberto desses arquivos, com semente 104, uma palavra trocada das duas formas dá a mesma cópia, byte a byte (`scripts/experiments/v104_listing.py`).
3. **Agente.** Quatro sessões com o mesmo pedido e o mesmo documento: duas com a Skill da v0.103 e duas com a nova. O documento é um dos arquivos públicos, com cerca de 45 mil letras e 12 descuidos postos por sorteio.

### Critérios

- 1 e 2: nenhuma diferença, nenhum erro não tratado.
- 3: com a Skill nova, as duas sessões entregam uma cópia que passa em `docx check`; os descuidos corrigidos, somados, não são menos que com a anterior; e o texto escrito pelo agente, somado, é menor.
- A suíte inteira passa.

Se o 3 falhar, os comandos saem, mas a Skill não manda usá-los primeiro, e o resultado é dito como foi.

## O que isso não prova

- Que o agente acha mais erros em qualquer documento. São quatro sessões, com um documento.
- Que os descuidos sorteados se parecem com os de uma pessoa.

## Resultado

**Passou.**

| Critério | Resultado |
|---|---|
| 1. Nada se perde na lista | 79 arquivos, 12.145 parágrafos em 167 páginas; nenhum perdido, repetido ou cortado |
| 2. Troca igual ao texto inteiro | 10.027 trocas, a mesma cópia nas duas formas em todos os arquivos |
| 3. Agente | passou, veja abaixo |
| 4. Suíte | passa |

A lista, com os avisos, tem 3,1 milhões de letras. O JSON tem 7,3 milhões.

| Duas sessões de cada lado, somadas | Skill da v0.103 | Skill nova |
|---|---:|---:|
| descuidos corrigidos | 22 de 24 | 22 de 24 |
| texto escrito pelo agente, em tokens | 16.841 | 6.978 |
| tempo | 173 s | 93 s |
| respostas cortadas por serem longas | houve, nas duas | nenhuma |
| outros parágrafos mudados | 0 | 0 |

O descuido que ficou nas quatro estava no resumo em inglês. O pedido era revisar o português, e as quatro sessões avisaram a pessoa.

**O que não melhorou:** o número de descuidos achados foi o mesmo. A Skill nova chega lá com menos trabalho.

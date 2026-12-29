# v0.106: a dúvida como comentário no Word

## Por que esta rodada

Desde a v0.102, uma correção no Word sai como controle de alterações. Mas nem tudo que um revisor vê é erro: um termo que pode estar certo, um deslize no resumo em inglês, uma frase ambígua. Isso ficava só na resposta do agente, longe do texto. Na v0.105, em PDF, o comentário resolveu esse caso.

## O que muda

| Antes | Agora |
|---|---|
| dúvida só na resposta | `docx comment doc.docx notas.json --out copia.docx` põe o comentário em cima das palavras |
| cópia só com correções | `docx apply ... --track --comments notas.json`: correções e dúvidas na mesma cópia |
| `docx check` recusava uma cópia comentada | confere que, tirados os comentários novos, o resto é igual |

O formato é o das correções: `{"p12": [["palavras como estão", "o comentário"]]}`. Uma frase sozinha, `{"p12": "o comentário"}`, vale para o parágrafo inteiro. Citação, link e campo são tomados inteiros. O Word não aceita comentário em nota de rodapé, cabeçalho ou rodapé, e o programa diz isso.

## Conferência

Vinte e cinco arquivos Word públicos, em português, do Zenodo, com licença CC BY, que ninguém abriu (`scripts/v106_build_word_files.py`). De cada um, até 25 trechos sorteados, com semente 106, de 1, 3 ou 6 palavras (`scripts/experiments/v106_word_comments.py`). **O juiz do lugar é o Microsoft Word:** ele abre a cópia, sem reparo, e diz que texto está embaixo de cada comentário.

### Critérios

1. **Lugar.** Nenhum comentário perdido nem em cima de outras palavras. Pegar mais do que o trecho só é aceito quando ele toca uma citação, um link ou um campo.
2. **Cópia.** O texto de todos os parágrafos é igual ao do original, nenhum erro não tratado, e o Word abre todas as cópias.
3. **Agente.** Duas sessões novas, com o documento e o pedido da v0.104, comparadas com as duas da Skill de então (22 de 24 descuidos corrigidos). As duas entregam uma cópia com controle de alterações que passa em `docx check`; os descuidos corrigidos ou comentados, somados, não são menos que 22; e a dúvida que a resposta conta está também num comentário da cópia.
4. A suíte inteira passa.

Se o 3 falhar, os comandos saem, a Skill fica como estava, e o resultado é dito como foi.

### Confirmação do critério 3

O critério 3 falhou em uma parte. As duas cópias passaram em `docx check`, e os descuidos corrigidos ou comentados foram 23 de 24. Mas uma das sessões contou três dúvidas só na resposta, sem pôr na cópia. Na Skill, a instrução estava no meio de um parágrafo longo; agora tem um item próprio.

A confirmação usa outro documento, o da confirmação da v0.105, em Word, com outros 12 descuidos, e duas sessões novas. O critério é o mesmo: as duas cópias passam em `docx check`, ao menos 22 de 24 descuidos corrigidos ou comentados, e cada dúvida da resposta está num comentário da cópia. Se falhar, a Skill fica como estava na v0.105.

**A confirmação falhou.** As duas cópias passaram e os 24 descuidos foram corrigidos, mas uma sessão contou uma sugestão de estilo só na resposta. O documento também quase não tinha dúvidas, e por isso provaria pouco. A Skill volta ao texto da v0.105; os comandos saem.

## O que isso não prova

- Que as dúvidas do agente são boas. A conferência mede onde o comentário fica, não o que ele diz.
- Que outro programa mostra o comentário como o Word mostra.

## Resultado

**Os comandos passaram; a mudança da Skill não.**

| Critério | Resultado |
|---|---|
| 1. Lugar | 621 trechos sorteados em 25 arquivos: 554 comentados, todos em cima das palavras exatas, segundo o Word; 67 recusados porque se repetem no parágrafo |
| 2. Cópia | o texto é o mesmo em todos os parágrafos, nenhum erro, e o Word abriu as 25 cópias sem reparo |
| 3. Agente, primeira medida | **reprovou**: 23 de 24 descuidos, as duas cópias passam em `docx check`, mas uma sessão contou três dúvidas só na resposta |
| 3. Agente, confirmação | **reprovou**: 24 de 24 descuidos, mas uma sessão contou uma sugestão só na resposta |
| 4. Suíte | passa |

A Skill fica como na v0.105. O uso dos comentários pelo agente é o assunto da próxima versão.

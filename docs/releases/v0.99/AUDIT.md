# Auditoria da v0.99

## O que muda

Num arquivo Word, a cópia corrigida agora muda também o parágrafo que tem **itálico, link, nota ou citação posta por um gerenciador de referências**. Antes, um só desses elementos deixava o parágrafo inteiro sem correção.

- Cada palavra guarda o formato que tinha.
- O link, a citação, a chamada da nota e o comentário não mudam. Uma correção que encosta neles é recusada, com o motivo.
- `docx extract` marca esses parágrafos com `in_place` e diz em `fixed` o que não pode mudar.
- `rewrite` com um `.docx` lista em `kept_original` os parágrafos que não couberam e ficaram como estavam.
- O original continua intocado: a correção sai num arquivo novo.

## Resultado

| O que foi testado | Resultado |
|---|---|
| 3.000 parágrafos montados ao acaso | nenhum caso errado |
| arquivo escrito, corrigido e reaberto no Word 16 | abriu sem reparo, com as correções certas |
| 40 arquivos públicos do Zenodo | 1.198 de 1.208 correções entregues, nenhuma errada, nenhum erro do programa |

Em duas sessões, o agente corrigiu os 10 descuidos de um capítulo inventado, com citações do Zotero, sem mexer nelas.

As 10 recusas eram dentro do endereço de um link. Um segundo programa, que não usa a conferência do VozNativa, chegou ao mesmo resultado.

**Texto que pode ser corrigido:** de 74% para 97% das palavras nos 40 arquivos públicos. Em dois trabalhos acadêmicos cheios de notas e citações, de 20% para 97%.

## Limites

- O teste principal trocou **uma letra por parágrafo**. Em mudanças maiores, nenhuma saiu errada, mas o programa recusa mais: 28% quando se trocam dez palavras seguidas.
- Só 2 dos 40 arquivos públicos têm campo de citação. A prova com citações vem do sorteio, do arquivo feito no Word e dos dois trabalhos acadêmicos.
- A bibliografia do Zotero e o sumário ficam fechados: o Word escreve esse texto de novo, e a correção se perderia.
- Parágrafo com tabulação, quebra de linha, imagem, equação, caixa de texto ou alteração controlada continua fechado.
- Só um arquivo foi aberto no Word de verdade. Nos 40 públicos, a prova é que o arquivo ficou igual fora das letras trocadas.

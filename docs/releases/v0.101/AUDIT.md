# Auditoria da v0.101

## O que muda

- **Nota de rodapé e nota de fim** podem ser corrigidas na cópia, como o corpo. Antes, só eram lidas.
- **Parágrafo recuado com a tecla Tab** também.
- **Uma frase pode ser trocada por outra mesmo quando nela havia uma palavra em itálico.** O relatório lista em `format_dropped` as palavras que saíram com o seu formato.
- Em parágrafo sem formatação, o programa escreve só as letras que mudaram. Antes, ele escrevia o parágrafo inteiro de novo.

O número da nota e a chamada dela no texto não mudam. Cabeçalho, rodapé da página e comentário continuam só de leitura.

## Resultado

Arquivos públicos do Zenodo que ninguém tinha aberto:

| | Arquivos | Correções em notas | Cópias erradas |
|---|---:|---:|---:|
| primeira medida | 29 | 62 de 62 | 1 |
| confirmação, com o defeito corrigido | 10 | 22 de 22 | 0 |

O Word 16 abriu, sem reparo, um arquivo com o parágrafo e a nota corrigidos.

**A primeira medida reprovou em 1 arquivo.** O texto e o formato estavam certos, mas dois pedaços vizinhos de mesmo formato tinham sido juntados num só, e o plano não aceitava isso. A causa era antiga e foi corrigida. A confirmação foi feita em outros 10 arquivos.

## Limites

- Só arquivos com nota entraram na conta. No Zenodo eles são poucos: 1 em cada 7.
- Trocar dez palavras seguidas ainda é recusado em 19% dos parágrafos com formatação, contra 26% antes. Nesses casos, a frase fica como estava, e o relatório diz qual.
- O programa avisa que o itálico saiu, mas não sabe se ele fazia falta.
- Um só arquivo foi aberto no Word de verdade.

# Auditoria da v0.109

## O que muda

- **Word danificado é recusado inteiro.** Antes, um arquivo cortado no meio podia ser lido em parte sem aviso: numa busca, 75 de 196 parágrafos. Outros danos derrubavam o programa.
- **O formato é reconhecido pelo conteúdo, não pelo nome.** Para .doc, .odt, .rtf, apresentação, planilha, imagem e página da internet salva como documento, a mensagem diz o que é e o que fazer. Antes, um RTF era lido com os códigos de formatação junto do texto.
- **Texto do Windows é lido.** O que vem do Bloco de Notas antigo (Windows-1252) ou do PowerShell (UTF-16) era recusado, inclusive a lista de correções do próprio agente.
- **Arquivo aberto no Word:** a mensagem diz para fechá-lo, em vez de só "sem permissão".
- **A cópia tem o nome certo:** `docx comment --out copia.pdf` gravava um Word com nome de PDF, e agora é recusado.
- **Lista de correções malfeita:** a mensagem mostra a linha do erro ou o formato certo. Antes, algumas derrubavam o programa.

## Resultado

Estragamos de propósito 25 Word e 25 PDFs públicos que não tinham servido para achar os defeitos, e demos cada um aos comandos de ler, revisar, comparar e comentar: 1.484 execuções, **nenhum erro técnico**.

| Estragos | Recusado, com o motivo | Mesmo texto do original | Lido, com a parte perdida avisada | Lido em parte sem aviso |
|---|---|---|---|---|
| 246 em Word | 166 | 71 | 9 | **0** |

Dos 125 estragos em PDF, 76 foram recusados e 49 lidos. Nesses 49 não dá para garantir que nada se perdeu.

Em 221 arquivos inteiros, o texto e os avisos são os mesmos da v0.108, sem perda de velocidade. Só mudou a mensagem de dois que já eram recusados: são páginas da internet salvas como .pdf.

## Documentação e site

- README e índice da documentação mais curtos. Os resultados estão em [RESULTS.md](../../evaluation/RESULTS.md), as versões em [releases/README.md](../README.md), e há um [guia de Word e PDF](../../guide/DOCUMENTS.md).
- O site mostra o trabalho com Word e PDF, e a lista de resultados rola dentro da própria caixa.

## Limites

- PDF danificado nem sempre é percebido: o leitor conserta o que consegue e não conta o que perdeu.
- Windows-1252 é uma suposição, boa para português. Por isso o programa avisa e pede para conferir os acentos.
- .odt, .doc e .rtf continuam sem leitura direta: é preciso salvar como .docx.
- Nenhuma sessão do agente foi feita nesta versão.

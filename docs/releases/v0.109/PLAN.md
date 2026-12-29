# v0.109: arquivo danificado, em outro formato ou aberto no Word

## Por que esta rodada

Desde a v0.103 o agente lê, corrige e comenta Word e PDF direto, e tudo foi medido com arquivos bons. Uma busca com arquivos ruins, antes desta rodada, achou:

- um Word cortado no meio era lido como se estivesse inteiro: 75 de 196 parágrafos, sem aviso;
- um Word danificado derrubava o programa com erro técnico;
- RTF era lido com os códigos de formatação junto do texto;
- um arquivo aberto no Word dava "sem permissão para ler", sem dizer por quê;
- texto gravado pelo Bloco de Notas antigo ou pelo PowerShell do Windows era recusado, inclusive a lista de correções do próprio agente;
- `docx comment --out copia.pdf` gravava um Word com nome de PDF.

## O que muda

- Arquivo danificado é recusado, com o motivo e o que fazer. Uma nota de rodapé danificada é contada como não lida.
- Arquivo de outro formato é reconhecido pelo conteúdo, não pelo nome: .doc, .odt, .rtf, .pptx, .xlsx, imagem. A mensagem diz como salvar em .docx.
- Texto em UTF-16 com marca ou em Windows-1252 é lido, com um aviso.
- A mensagem diz quando o arquivo pode estar aberto em outro programa, quando a pasta não existe e em que linha o JSON quebrou.
- A cópia de um Word só sai como .docx, e a de um PDF só como .pdf.

## Conferência

1. **Danificados.** Os 25 Word e os 25 PDFs da v0.108, que não entraram na busca dos defeitos, com dez estragos por Word e cinco por PDF (`scripts/experiments/v109_damaged.py`), nos comandos `extract`, `diagnose`, `compare` e `comment`.
2. **Inteiros.** Os mesmos 50 e os outros 130 arquivos públicos já usados, lidos por esta versão e pela v0.108.
3. **Dia a dia.** Os casos de `evals/test_v109_files.py`.

### Critérios

1. Nenhum erro técnico: todo comando termina com resultado ou com uma mensagem.
2. Nenhum Word danificado é lido só em parte sem dizer: ou o texto é o do original, ou o arquivo é recusado, ou a parte não lida é contada.
3. Os arquivos inteiros dão o mesmo texto e os mesmos avisos nas duas versões, e nenhum é recusado a mais, salvo se o Word também não o abre.
4. A leitura dos 90 Word não fica mais de 10% mais lenta.
5. A suíte inteira passa.

## Resultado

Estragamos de propósito 25 Word e 25 PDFs públicos que não tinham servido para achar os defeitos, e demos cada um aos comandos de ler, revisar, comparar e comentar: 1.484 execuções, **nenhum erro técnico**.

| Estragos | Recusado, com o motivo | Mesmo texto do original | Lido, com a parte perdida avisada | Lido em parte sem aviso |
|---|---|---|---|---|
| 246 em Word | 166 | 71 | 9 | **0** |

Dos 125 estragos em PDF, 76 foram recusados e 49 lidos. Nesses 49 não dá para garantir que nada se perdeu.

Em 221 arquivos inteiros, o texto e os avisos são os mesmos da v0.108, sem perda de velocidade. Só mudou a mensagem de dois que já eram recusados: são páginas da internet salvas como .pdf.

Os cinco critérios foram cumpridos.

A primeira CI (#232) reprovou: com o pypdf 7.4.2, mais novo que o da medida, uma frase técnica em inglês do leitor aparecia antes da nossa mensagem. Foi corrigido. Com essa versão, comentar nos 125 PDFs danificados deu 69 cópias e 56 recusas, sem erro técnico.

## O que isso não prova

- Que um PDF danificado é sempre percebido. O leitor de PDF conserta o que consegue e não conta o que perdeu.
- Que a mensagem é entendida por quem a lê. Isso depende do agente e da pessoa.

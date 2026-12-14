# Pesquisa focada da v0.12.0 (VN12-CP1)

> Triagem por problema material desta rodada, 14/12/2026: páginas oficiais, documentação e fontes secundárias rotuladas como tais. Não é revisão sistemática nem análise jurídica de licença. Pergunta, alternativas, decisão (ADOPT/ADAPT/EXPERIMENT/REJECT) e lacunas. Fontes de metodologia do prompt da rodada (TDFlow, TDD-Agent, evals de skills e de agentes, harness, CheckList) continuam como referência da [METHODOLOGY](../../evaluation/METHODOLOGY.md) e da proposta [`ADAPTIVE_ASSURANCE_RESEARCH_20261207.md`](../../ADAPTIVE_ASSURANCE_RESEARCH_20261207.md) (R01–R16); não foram reproduzidas.

## P1. Ler e editar DOCX com cobertura e sem estragar o pacote

| Alternativa | O que resolve | Limite verificado | Decisão |
|---|---|---|---|
| Leitor atual (`voznativa/docx.py`, regex sobre `document.xml`, sem re-serializar) | edição de parágrafo uniforme em cópia, partes copiadas byte a byte, checagem por parte | não diz o que deixou de ler (cabeçalhos, notas, comentários, caixas de texto); não relê o arquivo gravado | **ADAPT**: acrescentar relatório de cobertura, detecção de pacote inseguro e releitura do arquivo efetivo |
| python-docx 1.2 ([API de comentários](https://python-docx.readthedocs.io/en/latest/api/comments.html), [análise](https://python-docx.readthedocs.io/en/latest/dev/analysis/features/comments.html)) | ler/criar comentários | sem respostas encadeadas; sem suporte a revisões (issue #340 aberta; `.text` não representa texto dentro de `w:ins`/`w:del`, [issue #566](https://github.com/python-openxml/python-docx/issues/566)); coleções de parágrafos não provam cobertura | **REJECT** como dependência do produto (usada só como leitor independente em teste quando instalada) |
| docx-revisions / docx-editor (PyPI, terceiros) | ler/escrever `w:ins`/`w:del`, comentários | projetos pequenos, sem avaliação nossa; Track Changes exige semântica real verificada no Word | **EXPERIMENT futuro** (v0.12.x), não nesta rodada |
| Word real por COM ([Open XML](https://learn.microsoft.com/en-us/office/open-xml/word/overview), [tracked changes](https://learn.microsoft.com/en-us/office/dev/add-ins/word/manage-tracked-changes)) | prova de abertura sem reparo, contagem de revisões e comentários, exportação para PDF | só Windows com Word; não é dependência; COM pode travar em diálogo | **ADOPT como instrumento de qualificação** (`scripts/v012_word_check.py`), nunca no caminho do produto |
| Open XML SDK (.NET), LibreOffice | validação de esquema; render alternativo | LibreOffice não prova Word; SDK exige .NET | **REJECT** nesta rodada |

## P2. PDF: o que foi lido e o que não

| Alternativa | O que resolve | Limite | Decisão |
|---|---|---|---|
| pypdf (BSD, já opcional) | texto por página, imagens por página, criptografia | ordem de leitura de colunas, OCR, tabelas | **KEEP + ADAPT**: cobertura por página (com texto, sem texto, com imagem) e limites no relatório |
| pdfplumber (MIT, segundo fonte secundária) | tabelas e caixas de palavra | dependência nova; não resolve OCR | **EXPERIMENT futuro** se tabela em PDF virar requisito |
| PyMuPDF ([about](https://pymupdf.readthedocs.io/en/latest/about.html)) | render e extração rápidos | AGPL-3.0 ou licença comercial | **REJECT** sem análise de licença do mantenedor |
| Docling ([docs](https://docling-project.github.io/docling/), [relatório técnico](https://arxiv.org/abs/2408.09869)) | layout, tabelas, OCR, modelo de documento | código MIT, modelos com licenças próprias, instalação pesada; conversão não prova editabilidade | **EXPERIMENT futuro** como leitor opcional; não incorporado |
| Leitura nativa do host (PDF/visão do agente) | figura, layout, tabela que muda interpretação | depende do host e de autorização de envio | **ADOPT na Skill**: o agente lê o original quando pode; o relatório do engine diz o que a extração não cobre |

## P3. V011-GAP-36 (modalidade)

Sem pesquisa externa nova: a pergunta é de oráculo interno. Referência: invariância × expectativa direcional ([CheckList](https://aclanthology.org/2020.acl-main.442/)). A hipótese (substituição × inserção) está no [PLAN](PLAN.md); resultado em [QUALIFICATION](QUALIFICATION.md).

## Lacunas

Sem comparação executada entre leitores de PDF; sem análise de licença de modelos do Docling; Lispector, ARAMIS, LanguageTool e corpora citados no prompt não foram avaliados nesta rodada (não mudam nenhuma decisão do P0).

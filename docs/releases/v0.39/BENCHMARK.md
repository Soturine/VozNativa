# O `diagnose` ao lado do LanguageTool: resultado

Medido em 25/12/2026 pelo [plano congelado](BENCHMARK_PLAN.md), em 134.707 palavras de textos já lidos. Resultado **exploratório**: os textos já serviram para ajustar o VozNativa, e quem leu os alertas é o mesmo agente que o mantém. Números: `evals/v039/TOOLS_BENCHMARK.json`; rótulos: `evals/v039/TOOLS_LABELS.json`, gravados antes de abrir a chave.

## Em uma frase

O LanguageTool acha muita coisa que o VozNativa não procura, mas em texto já publicado erra mais do que acerta, e é lento. **Não passou no critério e não vira opção do VozNativa.**

| Critério | Resultado |
|---|---|
| 1. acha 70% dos tipos que o VozNativa não cobre | **passou:** 432 de 531 (81%) |
| 2. 70% dos alertas lidos estão certos | **falhou:** 29 de 77 (38%), com 3 em dúvida |
| 3. até 60 s por 100 mil palavras | **falhou:** 298 s |

## Deslizes colocados de propósito

| Tipo | casos | VozNativa | LanguageTool |
|---|---|---|---|
| "nós vai" | 50 | 27 | 49 |
| plural pela metade | 120 | 107 | 91 |
| crase antes de verbo | 50 | 50 | 50 |
| "haviam pessoas" | 6 | 4 | 3 |
| palavra repetida | 120 | 95 | 120 |
| "seje", "esteje" | 63 | 63 | 63 |
| **os seis que o VozNativa diz cobrir** | **409** | **346 (85%)** | **376 (92%)** |
| letra trocada | 120 | 0 | 119 |
| acento perdido | 120 | 0 | 119 |
| verbo no singular com sujeito plural | 55 | 0 | 45 |
| artigo do gênero errado | 120 | 0 | 113 |
| "mais" por "mas" | 108 | 0 | 33 |
| "a" por "há" | 8 | 0 | 3 |

Nos próprios tipos do VozNativa o LanguageTool acha mais. Quem quer um corretor ortográfico deve usar um, e o LanguageTool é uma boa escolha.

## Texto publicado

| | VozNativa | LanguageTool |
|---|---|---|
| alertas | 10 | 3.094 |
| por mil palavras | 0,07 | 22,97 |
| lidos | 10 | 80 |
| certos / falsos / em dúvida | 5 / 4 / 1 | 29 / 48 / 3 |
| tempo | 22 s | 401 s |

Dos 29 certos do LanguageTool, cerca de 25 são só um espaço sobrando, deixado pela extração do texto. Dos 39 alertas de ortografia lidos, nenhum estava certo: eram nomes próprios, termos de ciência e estrangeirismos.

Ficou uma hipótese, que só vale em textos novos: as categorias de gramática e de palavras confundidas do LanguageTool parecem precisas. Ela não foi testada, porque separar as categorias depois de ver os números seria escolher o resultado.

## O que não foi executado, e por quê

| Ferramenta | Motivo |
|---|---|
| [CoGrOO 4](https://github.com/cogroo/cogroo4) (Apache 2.0) | não há pacote pronto; exige compilar com Maven, que esta máquina não tem |
| [Vale](https://github.com/errata-ai/vale) (MIT) | é um motor de regras; não traz nenhuma de português |
| [spaCy](https://spacy.io/models/pt) (modelos CC BY-SA) | já testado na v0.3: uma detecção nova em 167, não adotado |
| [Stanza](https://stanfordnlp.github.io/stanza/performance.html) | analisa a sintaxe, não aponta erro; depende do PyTorch |
| [Hunspell pt_BR](https://github.com/LibreOffice/dictionaries/tree/master/pt_BR) (LGPLv3 e MPL) | só ortografia, e o LanguageTool já mostrou o custo dela em nomes e termos |
| agente com e sem a Skill | medido na v0.24: empate em seis tarefas |

Nenhuma dependência foi acrescentada e nenhuma regra de outra ferramenta foi copiada.

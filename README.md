<div align="center">

# VozNativa

**Reescreve em português brasileiro sem mudar o que você disse.**

[Read in English](README.EN.md) | [Ver funcionando](https://soturine.github.io/VozNativa/) | [Instalar](#instalar) | [Modos](#modos) | [O que faz](#o-que-faz) | [Por dentro](#por-dentro) | [Limites](#limites)

<a href="https://soturine.github.io/VozNativa/"><img src="site/demonstracao.gif" width="820" alt="Um texto corporativo com duas fórmulas vazias. As fórmulas são riscadas e somem; a data, a negação e o valor ficam marcados e não mudam."></a>

</div>

Peça a um modelo para melhorar um e-mail e ele melhora mesmo. Às vezes, no caminho, "não pode ultrapassar" vira "pode chegar a", e ninguém percebe.

VozNativa tira as fórmulas que denunciam texto de modelo, mantém a voz de quem escreveu e **confere a reescrita antes de entregar**: números, datas, valores, negações, condições, nomes e citações. Se a versão nova estraga um deles, ela é reprovada. Se nenhuma versão passa, você recebe o original.

É uma **Agent Skill** (Claude Code, Codex, Gemini CLI e qualquer agente que leia `SKILL.md`) e um **pacote Python com linha de comando**.

## Antes e depois

> **Antes:** É importante destacar que o relatório trimestral será enviado até sexta-feira, 14/11/2025. Vale ressaltar que o orçamento não pode ultrapassar R$ 12.000,00.
>
> **Depois:** O relatório trimestral será encaminhado até sexta-feira, 14/11/2025. O orçamento não pode passar de R$ 12.000,00.

E o que acontece quando a reescrita erra. São respostas reais do verificador:

| A reescrita diz | Resposta | Por quê |
|---|---|---|
| "…será encaminhado até sexta-feira… **não pode** passar de R$ 12.000,00" | nada encontrado; falta um juiz | os fatos estão lá, mas isso não prova que o sentido é o mesmo |
| "…O orçamento **pode** passar de R$ 12.000,00" | reprovada | a negação sumiu |
| "O relatório **vai até** sexta-feira…" | vai para revisão | a ação de enviar sumiu |

## Para quem é

- **Quem escreve com ajuda de modelos** e quer um texto que soe como seu, sem conferir cada número depois.
- **Quem coloca modelos em produtos** e precisa de uma barreira que reprove reescritas que mudam valor, prazo ou negação.
- **Quem revisa documentos longos**, em Word ou Markdown, com tabelas e código que ninguém pode tocar.
- **Quem pesquisa português do Brasil** e quer corpora com licença registrada e medidas que se repetem.

## Modos

Você escolhe quanto ela pode mexer:

| Modo | O que faz |
|---|---|
| `PRESERVE` | não toca no texto; só confere |
| `REVIEW` | aponta os problemas e deixa a decisão com você |
| `PROOFREAD` | corrige só erro formal de alta confiança, sem chamar modelo |
| `POLISH` | tira fórmulas e melhora o ritmo, com o mesmo conteúdo |
| `ADAPT` | leva o texto para outro canal, público ou tamanho |
| `CREATE` | escreve um texto novo só com as fontes que você der (pela Skill) |

Em nenhum deles ela muda sozinha um fato, uma causa, uma intenção ou um compromisso. Se o texto já está bom, a resposta é não mudar, e o modelo nem é chamado.

## O que faz

- **Confere reescritas**, inclusive as feitas por outra ferramenta. Aponta valor trocado, negação deslocada, condição perdida, citação alterada, causa inventada.
- **Separa erro de gosto.** "Fazem dois anos" é problema de concordância; "tem muita gente" é variante legítima do português do Brasil.
- **Não corrige a fala dos outros.** Dentro de uma citação, só sugere.
- **Reconhece o contexto**: gênero, canal, registro, época e variedade. Quando não sabe, diz que não sabe e protege mais.
- **Aprende a sua voz** a partir de amostras, por canal, sem guardar o texto.
- **Só usa palavra regional com prova.** Um atlas com fonte, lugar e período diz onde "macaxeira" está atestada; sem registro, ela se abstém.
- **Respeita grafia antiga.** "Pharmacia" num texto de 1920 não é erro. Antes de corrigir, a Skill consulta como se escrevia na época. Se a reescrita atualizar a grafia, você recebe a lista do que mudou.
- **Divide documentos longos** em partes. Código e tabelas nunca vão para o modelo, e o documento inteiro é conferido no fim.
- **Lê e reescreve Word** numa cópia, sem gravar no original, com controle de alterações se você quiser aceitar ou recusar cada mudança, e comentários em cima das palavras.
- **Lê PDF como quem o escreveu**: junta o parágrafo que a página cortou e deixa de fora cabeçalho, número de linha e tabela. Também comenta uma cópia, com o destaque em cima das palavras ([guia de Word e PDF](docs/guide/DOCUMENTS.md)).
- **Acha o que está escondido**: frase em letra branca ou fora da página, espaço invisível, letra de outro alfabeto. Se for uma ordem para a IA, o agente é avisado para não obedecer e contar a você.
- **Conhece as regras da prova**: redação do Enem de 1998 a 2026, Fuvest, Unicamp, Unesp, Encceja e manuais de universidades, cada edição com a fonte oficial. Não inventa nota.
- **Explica o que fez** num relatório local com o antes, o depois e o motivo de cada mudança.

## Instalar

Requer Python 3.11 ou mais novo e uma única dependência, PyYAML. O pacote ainda não está no PyPI.

**Como Skill**

| Agente | Como instalar |
|---|---|
| Claude Code | `git clone https://github.com/Soturine/VozNativa.git ~/.claude/skills/voznativa` |
| Codex | `git clone https://github.com/Soturine/VozNativa.git ~/.agents/skills/voznativa` |
| Gemini CLI | `gemini skills install https://github.com/Soturine/VozNativa --consent` |

Depois é só pedir: *"revise este e-mail sem mudar os prazos"* ou *"resume esta notícia para o grupo"*. A pasta precisa se chamar `voznativa`. O teste de ponta a ponta no Gemini CLI ainda não foi feito ([estado por agente](docs/guide/AGENT_SKILL.md)).

**Na linha de comando**

```bash
git clone https://github.com/Soturine/VozNativa.git
cd VozNativa
python -m pip install .
voznativa demo
```

O `demo` mostra a comparação, o plano e o diagnóstico sem modelo, sem chave e sem rede. Ambiente virtual, Windows e instalação por tag: [guia de instalação](docs/guide/INSTALL.md).

## Usar

Nada aqui chama um modelo:

```bash
voznativa compare examples/quickstart/original.txt examples/quickstart/candidata-ruim.txt    # reprova: a negação sumiu
voznativa plan examples/quickstart/original.txt      # o que cortar, e por quê
voznativa plan examples/quickstart/email.txt         # "no_change": o e-mail já está bom
voznativa diagnose examples/quickstart/erros.txt     # "à partir"; "o o" repetido; 13/11/2026 não é terça-feira
voznativa rewrite examples/quickstart/erros.txt --mode PROOFREAD --text-only    # corrige a crase; o resto é com você
voznativa route examples/quickstart/email.txt        # gênero, estrutura e proteções
voznativa integrity examples/quickstart/email.txt    # caracteres escondidos
```

Para reescrever com um modelo, passe o comando dele. O texto vai para o provedor desse modelo:

```bash
voznativa rewrite texto.txt --cmd '["claude", "-p", "--tools", ""]'
```

Servidor local, juiz independente e configuração: [guia de provedores](docs/guide/PROVIDERS.md).

## CLI

`voznativa --help` lista os 40 subcomandos. Os que mais importam:

| Comando | Para quê |
|---|---|
| `compare` | conferir uma reescrita contra o original; sai com 0 aprovada, 1 reprovada, 2 revisão, 3 falta juiz; com `--plain`, explica em português comum |
| `rewrite` | o ciclo completo, com `--mode`, `--long-form`, `--protect` e `--dry-run` |
| `plan` | o que mudaria, sem mudar |
| `diagnose` | erros, contradições e escolhas legítimas do original |
| `profile` | perfil de voz a partir de amostras |
| `atlas` | variação regional e histórica com fonte |
| `docx` | Word: extrair, corrigir ou comentar uma cópia, conferir |
| `pdf` | PDF: extrair o texto por página, lista curta com os avisos, comentários em cima das palavras numa cópia |
| `integrity` | caracteres invisíveis e trocados |

Todas as opções estão na [referência da CLI](docs/guide/CLI.md).

## Por dentro

```mermaid
flowchart LR
  T[Texto e pedido] --> R[Lê o contexto]
  R --> L[Marca o que é fixo]
  L --> P{Há o que mudar?}
  P -->|não| N[Devolve igual]
  P -->|sim| E[O modelo escreve]
  E --> C[Confere]
  C -->|falhou| E
  C -->|nada passou| O[Devolve o original]
  C -->|limpo| J[Juiz ou pessoa]
```

A decisão central é não confiar no modelo para julgar o próprio trabalho. Um inventário do original (o *ledger*) guarda valores, negações, condições e citações. A reescrita é comparada com ele por regras determinísticas, que dão a mesma resposta toda vez e não custam uma chamada. O modelo que escreveu não pode aprovar o que escreveu.

| Parte | Onde |
|---|---|
| contexto | [`voznativa/router.py`](voznativa/router.py) |
| valores e citações | [`voznativa/spans.py`](voznativa/spans.py) |
| verificador | [`voznativa/compare.py`](voznativa/compare.py) |
| diagnóstico | [`voznativa/diagnose.py`](voznativa/diagnose.py) |
| ciclo de reescrita | [`voznativa/engine.py`](voznativa/engine.py) |
| regras que o agente segue | [`SKILL.md`](SKILL.md) |

O registro de corpora tem 49 fontes, 7 integradas à avaliação, cada uma com o que a licença permite fazer.

## Resultados

Cada versão fixa o plano e os critérios antes da mudança e é testada **uma vez** em texto que o projeto nunca tinha lido. **O que não passa sai do produto, e o registro fica.** Exemplos:

- A proteção de citações que atravessam parágrafos reprovou em [duas rodadas](docs/releases/v0.28/AUDIT.md) e só entrou na [0.39](docs/releases/v0.39/AUDIT.md), com outra ideia: perguntar em vez de adivinhar onde a citação acaba.
- A mudança que faria o comparador aceitar mais reescritas boas salvou um terço delas. O plano pedia metade, e ela [ficou de fora](docs/releases/v0.39/PLAN_FAITHFUL.md).
- A regra que cala avisos falsos de plural perdeu um aviso certo a mais do que o plano deixava. Entrou na [0.40](docs/releases/v0.40/AUDIT.md) por **decisão do mantenedor**, e o registro diz que ela reprovou. Na [0.71](docs/releases/v0.71/AUDIT.md), errou 10 de 24 avisos em textos inteiros e virou nota.
- Quando nenhuma regra separa o erro do que é do texto, a decisão fica com você. "O o cliente" é só sugerido, porque às vezes a frase precisa das duas palavras: "o dobro da da Rússia".

| Medida em texto novo | Antes | Depois | Versão |
|---|---|---|---|
| frases escondidas em arquivos Word e PDF públicos, para dar ordens a quem revisa com IA, que o programa acha | não havia | 196 de 196 | [0.108](docs/releases/v0.108/AUDIT.md) |
| dúvidas que o agente conta na resposta e põe também num comentário do Word | 2 de 6 | 14 de 16 | [0.107](docs/releases/v0.107/AUDIT.md) |
| palavras de notas de rodapé que podem ser corrigidas, em 39 arquivos Word públicos | 0 de 2.509 | 2.491 de 2.509 | [0.101](docs/releases/v0.101/AUDIT.md) |
| palavras que podem ser corrigidas em 40 arquivos Word públicos | 74% | 97% | [0.99](docs/releases/v0.99/AUDIT.md) |
| avisos falsos em artigos científicos (não melhorou) | 33 de 238 | 39 de 256 | [0.98](docs/releases/v0.98/AUDIT.md) |
| avisos falsos em textos publicados, nos que foram lidos | 27 de 351 | 21 de 344 | [0.91](docs/releases/v0.91/AUDIT.md) |
| descuidos de quem escreve com pressa que o programa aponta, de 1.044 | 203 | 804 | [0.88](docs/releases/v0.88/AUDIT.md) |
| resumos certos que o programa reprova, em 773 | 273 | 133 | [0.83](docs/releases/v0.83/AUDIT.md) |
| acusações que o agente deixa contadas como fato, em 154 resumos | 12 | 4 | [0.82](docs/releases/v0.82/AUDIT.md) |
| perguntas sobre provas registradas que o agente responde certo: só com busca na web, e com a Skill chamada | 14 de 30 | 30 de 30 | [0.84](docs/releases/v0.84/AUDIT.md) |
| frases que o agente muda sem precisar em 136 resumos que já estavam certos | 804 | 381 | [0.80](docs/releases/v0.80/AUDIT.md) |
| palavra trocada pela oposta numa reescrita, e apontada | 493 de 1.609 | 1.434 de 1.609 | [0.73](docs/releases/v0.73/AUDIT.md) |
| e-mails, resumos e explicações para leigo com erro de fato, feitos por um agente com a Skill | 14 de 72 | 2 de 72 | [0.42](docs/releases/v0.42/AUDIT.md) |
| parágrafos de um PDF que saem inteiros | 2.493 de 3.184 | 3.005 de 3.184 | [0.55](docs/releases/v0.55/AUDIT.md) |

Estas resumem o programa. [Todas as medidas](docs/evaluation/RESULTS.md) estão na documentação.

São mais de 2.000 testes, conferidos em Linux e Windows com Python 3.11, 3.12 e 3.13. Toda correção entra com um teste que falhava antes dela.

Os textos são novos, mas quem escolheu a regra de coleta foi o próprio projeto. Isso mostra que o código faz o que promete, não que leitores preferem o resultado. O estado de cada promessa está na [matriz](docs/releases/v0.110/PROMISE_MATRIX.md).

## Limites

- **Não prova que o sentido é igual.** Quando nada é encontrado, a resposta ainda é "falta um juiz". Troca de pronome passa, e também o oposto que não está na lista ou é dito com outras palavras.
- **É severo.** Em textos de um modelo pequeno, o comparador recusa cerca de uma reescrita em cada três, e a maioria das recusadas é boa. Você recebe o original em vez de um risco.
- **Também acusa em falso.** Em textos já publicados, 6% dos avisos estavam errados na última leitura ([0.91](docs/releases/v0.91/AUDIT.md)). Em artigos científicos, a taxa muda muito de uma leitura para outra: 10% na [0.98](docs/releases/v0.98/AUDIT.md) e 4% na [0.100](docs/releases/v0.100/AUDIT.md). Cada aviso diz em `trust` quanto o seu tipo já errou; em texto que ninguém revisou, cerca de 1% ([0.93](docs/releases/v0.93/AUDIT.md)).
- **Não é corretor ortográfico.** Ele sugere a forma certa das palavras que mais gente erra ("voce", "excessão") e das digitadas com descuido evidente ("tranporte"). Para os outros erros de grafia, use o [LanguageTool](docs/releases/v0.39/BENCHMARK.md), que acha quase todos.
- **Não promete passar em detector de IA** nem atribui autoria. O projeto mede detectores; não ensina a contorná-los.
- **Não envia seu texto a ninguém** por conta própria. Se você ligar um modelo externo, o texto vai para ele.
- **Não remove marca d'água estatística** nem diz que um texto não tem.
- **PDF** não tem OCR nem edição de layout. **Word** cobre o texto do corpo, também em volta de itálico, notas e citações, e as notas de rodapé; a citação, a chamada da nota e as revisões ficam intactas. Parágrafo com tabulação, imagem ou equação não muda.

**Estado:** `0.110.0rc1`, candidata a versão final. A última estável é a `0.10.0`. Para a 1.0 faltam duas coisas que código não resolve: [revisão humana cega](docs/releases/v0.62/HUMAN_REVIEW.md) e um conjunto de teste escrito por alguém de fora.

## Contribuir

```bash
python -m pip install -e . build
python scripts/qualify.py
```

As regras do projeto estão no [perfil de engenharia](docs/engineering/ENGINEERING_PROFILE.md). O que vem a seguir está no [roadmap](ROADMAP.md), e o que mudou, no [changelog](CHANGELOG.md). Se fala uma variedade regional ou escreve profissionalmente em português, a revisão humana é a ajuda que mais faz falta.

[Documentação](docs/README.md) | [Primeiros passos](docs/guide/QUICKSTART.md) | [Word e PDF](docs/guide/DOCUMENTS.md) | [Problemas comuns](docs/guide/TROUBLESHOOTING.md)

## Licença

[MIT](LICENSE) para o código, a documentação e os exemplos. Corpora e dados de terceiros mantêm as próprias licenças ([detalhes](docs/policy/LICENSING.md)); nenhum texto de corpus é distribuído aqui.

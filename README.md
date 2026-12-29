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
- **Lê PDF como quem o escreveu**: junta o parágrafo que a página cortou e deixa de fora cabeçalho, número de linha e tabela. Também comenta uma cópia, com o destaque em cima das palavras.
- **Acha caracteres escondidos**: espaço invisível, letra de outro alfabeto, marca de direção.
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
| palavras de notas de rodapé que podem ser corrigidas, em 39 arquivos Word públicos | 0 de 2.509 | 2.491 de 2.509 | [0.101](docs/releases/v0.101/AUDIT.md) |
| avisos falsos em artigos: todos os avisos, e só os que o programa marca como `firm` | 14 de 322 | 3 de 194 | [0.100](docs/releases/v0.100/AUDIT.md) |
| palavras que podem ser corrigidas em 40 arquivos Word públicos | 74% | 97% | [0.99](docs/releases/v0.99/AUDIT.md) |
| avisos falsos em artigos científicos (não melhorou) | 33 de 238 | 39 de 256 | [0.98](docs/releases/v0.98/AUDIT.md) |
| descuidos de concordância postos em frases certas que o programa aponta, de 2.000 | 555 | 1.583 | [0.92](docs/releases/v0.92/AUDIT.md) |
| avisos falsos em textos publicados, nos que foram lidos | 27 de 351 | 21 de 344 | [0.91](docs/releases/v0.91/AUDIT.md) |
| descuidos de quem escreve como fala que o programa aponta, de 1.036 | 372 | 761 | [0.90](docs/releases/v0.90/AUDIT.md) |
| palavras sem acento que o programa aponta em texto de fórum, de 10.981 | 9.194 | 10.105 | [0.89](docs/releases/v0.89/AUDIT.md) |
| descuidos de quem escreve com pressa que o programa aponta, de 1.044 | 203 | 804 | [0.88](docs/releases/v0.88/AUDIT.md) |
| descuidos comuns postos em frases publicadas que o programa aponta, de 1.379 | 754 | 861 | [0.87](docs/releases/v0.87/AUDIT.md) |
| resumos certos que o programa reprova, em 773 | 273 | 133 | [0.83](docs/releases/v0.83/AUDIT.md) |
| acusações que o agente deixa contadas como fato, em 154 resumos | 12 | 4 | [0.82](docs/releases/v0.82/AUDIT.md) |
| perguntas sobre provas registradas que o agente responde certo: só com busca na web, e com a Skill chamada | 14 de 30 | 30 de 30 | [0.84](docs/releases/v0.84/AUDIT.md) |
| frases que o agente muda sem precisar em 136 resumos que já estavam certos | 804 | 381 | [0.80](docs/releases/v0.80/AUDIT.md) |
| achados certos de "chego as 8h" e "por ai" | não havia | 113 de 120 | [0.78](docs/releases/v0.78/AUDIT.md) |
| achados certos de "não sei porque", "a cidade que eu moro", "os mesmo critérios" e "cuja foi premiada" | não havia | 228 de 238 | [0.77](docs/releases/v0.77/AUDIT.md) |
| achados certos de "sua mensagens", "bastante pessoas", "embora ele é" e "as milhares" | não havia | 219 de 225 | [0.75](docs/releases/v0.75/AUDIT.md) |
| achados certos de "quanto a história do bairro", "há 20 km", "tão pouco" e "foi entregado" | não havia | 170 de 177 | [0.74](docs/releases/v0.74/AUDIT.md) |
| palavra trocada pela oposta numa reescrita, e apontada | 493 de 1.609 | 1.434 de 1.609 | [0.73](docs/releases/v0.73/AUDIT.md) |
| achados certos de "casos onde", "foi eu que", "que você gosta" e "mal educada" | não havia | 148 de 155 | [0.72](docs/releases/v0.72/AUDIT.md) |
| achados certos de hífen, lugar do pronome e vírgula entre sujeito e verbo | não havia | 283 de 286 | [0.70](docs/releases/v0.70/AUDIT.md) |
| achados certos de falta de acento e de erro de grafia ("voce", "excessão") | não havia | 323 de 333 | [0.69](docs/releases/v0.69/AUDIT.md) |
| achados certos de "bom censo", "a medida que", "devem haver", "dois pão" e parecidos | 39 avisos, 36 deles sem a forma certa | 259 de 269 | [0.68](docs/releases/v0.68/AUDIT.md) |
| achados certos de "se ele propor", "tinha chego", "cujo o", "das 8h as 18h" e outros treze descuidos | não havia | 438 de 441 | [0.66](docs/releases/v0.66/AUDIT.md) |
| achados certos de "esta sendo", "mais ele não", "nada haver", "derrepente" e outros quatro descuidos | não havia | 368 de 379 | [0.65](docs/releases/v0.65/AUDIT.md) |
| achados certos de "ainda sim", "graças as doações", "os alunos tem" e outros cinco descuidos | não havia | 464 de 481 | [0.64](docs/releases/v0.64/AUDIT.md) |
| resumos e mensagens que reprovam na conferência, sem deixar passar valor inventado | 50 de 366 | 41 de 366 | [0.63](docs/releases/v0.63/AUDIT.md) |
| duas pessoas trocadas entre si no resumo, e apontadas | 38 de 155 | 95 de 155 | [0.62](docs/releases/v0.62/AUDIT.md) |
| números postos no lugar de outro do original, e apontados | 348 de 510 | 409 de 510 | [0.61](docs/releases/v0.61/AUDIT.md) |
| pontos a conferir num resumo pedido, na metade dos textos | 6 | 4 | [0.59](docs/releases/v0.59/AUDIT.md) |
| resumos em que ele pergunta se palavras trocaram de lado | 191 de 514 | 22 de 514 | [0.58](docs/releases/v0.58/AUDIT.md) |
| achados certos de "devido as", "a dois anos atrás", "os mesmo artigos" e "existe muitos" | não havia | 388 de 392 | [0.57](docs/releases/v0.57/AUDIT.md) |
| respostas que negam a comparação que a sessão fez | 26 de 268 | 0 de 274 | [0.56](docs/releases/v0.56/AUDIT.md) |
| parágrafos de um PDF que saem inteiros | 2.493 de 3.184 | 3.005 de 3.184 | [0.55](docs/releases/v0.55/AUDIT.md) |
| linhas de tabela de PDF no meio do texto a corrigir | 596 de 692 | 6 de 692 | [0.55](docs/releases/v0.55/AUDIT.md) |
| nome trocado por outro num resumo: a falha diz qual é o nome errado | 2 de 120 | 103 de 120 | [0.53](docs/releases/v0.53/AUDIT.md) |
| afirmação da notícia que o resumo vira ao contrário, reprovada (desde a [0.80](docs/releases/v0.80/AUDIT.md), parte é pergunta ao agente) | 68 de 95 | 82 de 95 | [0.52](docs/releases/v0.52/AUDIT.md) |
| resumos e e-mails da Skill que o verificador ainda reprovava, em outras 160 notícias | 49 de 232 | 44 de 232 | [0.51](docs/releases/v0.51/AUDIT.md) |
| pedidos com pressa em que o agente usou a Skill | 104 de 128 | 117 de 128 | [0.50](docs/releases/v0.50/AUDIT.md) |
| respostas da Skill que citavam status ou código de alerta | 96 de 144 | 1 de 144 | [0.49](docs/releases/v0.49/AUDIT.md) |
| resumos e e-mails curtos da Skill que o verificador reprovava | 61 de 159 | 42 de 159 | [0.47](docs/releases/v0.47/AUDIT.md) |
| textos em que só enganos plantados foram corrigidos e que recebiam alerta falso | 47 de 760 | 8 de 760 | [0.45](docs/releases/v0.45/AUDIT.md) |
| sessões da Skill com um comando barrado pelo host | 30 de 64 | 0 de 64 | [0.43](docs/releases/v0.43/AUDIT.md) |
| palavras, em média, num recado ou e-mail pedido como curto | 134 | 85 | [0.43](docs/releases/v0.43/AUDIT.md) |
| e-mails, resumos e explicações para leigo com erro de fato, feitos por um agente com a Skill | 14 de 72 | 2 de 72 | [0.42](docs/releases/v0.42/AUDIT.md) |
| textos antigos em que a Skill consulta a grafia da época antes de corrigir | 2 de 20 | 20 de 20 | [0.41](docs/releases/v0.41/AUDIT.md) |
| textos antigos com só a grafia atualizada que recebiam alerta falso | 54 de 97 | 6 de 97 | [0.40](docs/releases/v0.40/AUDIT.md) |
| avisos de plural ("os livro") que estavam errados, nos que foram lidos | 170 de 391 | 13 de 140 | [0.40](docs/releases/v0.40/AUDIT.md) |
| palavra apagada numa citação que atravessa parágrafos, percebida | 0 de 153 | 153 de 153 | [0.39](docs/releases/v0.39/AUDIT.md) |
| mês trocado por outro, percebido | 9 de 60 | 58 de 60 | [0.39](docs/releases/v0.39/PLAN_VALUES.md) |
| "deve-se" no lugar de "pode-se", percebido | 0 de 53 | 53 de 53 | [0.39](docs/releases/v0.39/PLAN_VALUES.md) |
| avisos de mudança de tempo verbal que estavam errados, nos que foram lidos | 296 de 300 | 9 de 60 | [0.37](docs/releases/v0.37/AUDIT.md) |
| avisos de "para mim" antes de verbo que estavam errados, nos que foram lidos | 176 de 242 | 3 de 55 | [0.36](docs/releases/v0.36/AUDIT.md) |
| palavra repetida apagada sem perguntar | 2.082 | 0 | [0.35](docs/releases/v0.35/AUDIT.md) |
| avisos de "Tem" no lugar de "Há" que estavam errados, nos que foram lidos | 166 de 203 | 8 de 38 | [0.35](docs/releases/v0.35/AUDIT.md) |
| correções de "fazer" e "haver" que estragavam um plural certo, com registro formal | 79 de 354 | 1 de 236 | [0.33](docs/releases/v0.33/AUDIT.md) |
| citações que atravessam parágrafos alteradas pela correção automática | 138 de 178 | 0 de 178 | [0.29](docs/releases/v0.29/AUDIT.md) |
| citações com aspas misturadas (“assim") alteradas pela correção automática | 65 de 87 | 0 de 87 | [0.27](docs/releases/v0.27/AUDIT.md) |
| palavra apagada dentro de citação longa, percebida | 6 de 83 | 83 de 83 | [0.26](docs/releases/v0.26/AUDIT.md) |
| citações alteradas pela correção automática | 25 de 124 | 0 de 124 | [0.25](docs/releases/v0.25/AUDIT.md) |
| erros de crase injetados, percebidos | 186 de 206 | 203 de 206 | [0.24](docs/releases/v0.24/PROMISE_MATRIX.md) |

São mais de 2.000 testes, conferidos em Linux e Windows com Python 3.11, 3.12 e 3.13. Toda correção entra com um teste que falhava antes dela.

Os textos são novos, mas quem escolheu a regra de coleta foi o próprio projeto. Isso mostra que o código faz o que promete, não que leitores preferem o resultado. O estado de cada promessa está na [matriz](docs/releases/v0.106/PROMISE_MATRIX.md).

## Limites

- **Não prova que o sentido é igual.** Quando nada é encontrado, a resposta ainda é "falta um juiz". Troca de pronome passa, e também o oposto que não está na lista ou é dito com outras palavras.
- **É severo.** Em textos de um modelo pequeno, o comparador recusa cerca de uma reescrita em cada três, e a maioria das recusadas é boa. Você recebe o original em vez de um risco.
- **Também acusa em falso.** Em textos já publicados, 6% dos avisos estavam errados na última leitura ([0.91](docs/releases/v0.91/AUDIT.md)). Em artigos científicos, a taxa muda muito de uma leitura para outra: 10% na [0.98](docs/releases/v0.98/AUDIT.md) e 4% na [0.100](docs/releases/v0.100/AUDIT.md). Cada aviso diz em `trust` quanto o seu tipo já errou; em texto que ninguém revisou, cerca de 1% ([0.93](docs/releases/v0.93/AUDIT.md)).
- **Não é corretor ortográfico.** Ele sugere a forma certa das palavras que mais gente erra ("voce", "excessão") e das digitadas com descuido evidente ("tranporte"). Para os outros erros de grafia, use o [LanguageTool](docs/releases/v0.39/BENCHMARK.md), que acha quase todos.
- **Não promete passar em detector de IA** nem atribui autoria. O projeto mede detectores; não ensina a contorná-los.
- **Não envia seu texto a ninguém** por conta própria. Se você ligar um modelo externo, o texto vai para ele.
- **Não remove marca d'água estatística** nem diz que um texto não tem.
- **PDF** não tem OCR nem edição de layout. **Word** cobre o texto do corpo, também em volta de itálico, notas e citações, e as notas de rodapé; a citação, a chamada da nota e as revisões ficam intactas. Parágrafo com tabulação, imagem ou equação não muda.

**Estado:** `0.106.0rc1`, candidata a versão final. A última estável é a `0.10.0`. Para a 1.0 faltam duas coisas que código não resolve: [revisão humana cega](docs/releases/v0.62/HUMAN_REVIEW.md) e um conjunto de teste escrito por alguém de fora.

## Contribuir

```bash
python -m pip install -e . build
python scripts/qualify.py
```

As regras do projeto estão no [perfil de engenharia](docs/engineering/ENGINEERING_PROFILE.md). O que vem a seguir está no [roadmap](ROADMAP.md), e o que mudou, no [changelog](CHANGELOG.md). Se fala uma variedade regional ou escreve profissionalmente em português, a revisão humana é a ajuda que mais faz falta.

[Documentação](docs/README.md) | [Primeiros passos](docs/guide/QUICKSTART.md) | [Problemas comuns](docs/guide/TROUBLESHOOTING.md)

## Licença

[MIT](LICENSE) para o código, a documentação e os exemplos. Corpora e dados de terceiros mantêm as próprias licenças ([detalhes](docs/policy/LICENSING.md)); nenhum texto de corpus é distribuído aqui.

# v0.100: dizer em que aviso confiar

## Por que esta rodada

Três vezes o projeto corrigiu, uma por uma, as causas dos avisos falsos em artigos científicos. A leitura seguinte deu 14,9%, 13,9% e 15,2%. A taxa não cai, porque cada texto novo traz causas novas ([v0.98](../v0.98/PLAN.md#o-que-aprendi)).

O que se repete de uma leitura para outra é o **tipo** do aviso. "Infra-estrutura" quase nunca é alarme falso; "circulo" sem acento erra mais de uma vez em dez. Até a v0.99 o programa mostrava os dois do mesmo jeito.

## O que muda

Cada aviso do `diagnose` passa a trazer `trust` e `record`:

| `trust` | Quando | O que fazer |
|---|---|---|
| `firm` | o tipo foi lido 10 vezes ou mais, e errou em no máximo 8% | pode ser passado à pessoa |
| `check` | foi lido 10 vezes ou mais, e errou mais que isso | ler a frase antes |
| `unmeasured` | foi lido menos de 10 vezes | ler a frase antes |

`record` diz quantos avisos daquele tipo foram lidos e quantos estavam errados. As contagens vêm das cinco leituras de textos inteiros desde a v0.91: 1.691 avisos, 172 falsos. Elas ficam em `voznativa/data/diagnose_record.json`, feito por `scripts/v100_diagnose_record.py`. O arquivo só tem números.

Nenhum aviso entra, sai ou muda de texto.

## O que os dados já dizem

Escolhi os tipos por quatro leituras e conferi na quinta, uma de cada vez:

| Leitura de fora | Falsos nos firmes | Falsos nos outros |
|---|---:|---:|
| v0.91 | 5 de 132 | 20 de 230 |
| v0.91, segunda | 1 de 116 | 20 de 228 |
| v0.93 | 14 de 205 | 36 de 130 |
| v0.93, segunda | 6 de 97 | 27 de 141 |
| v0.98 | 3 de 96 | 40 de 316 |
| **todas** | **29 de 646 (4,5%)** | **143 de 1.045 (13,7%)** |

Isso é indício, não prova: vi os números antes de escolher os limites de 8% e de 10 leituras.

## Conferência

180 artigos do sorteio `thirteenth` de `scripts/v071_build_published_corpora.py` (SciELO Brasil, CC BY, 2026), nenhum repetido. A coleta imprime só contagens, e nenhum texto foi aberto antes deste commit. Leio todos os avisos, com a mesma regra da [v0.98](../v0.98/PLAN.md#conferência): caso duvidoso e descuido em fala transcrita contam como falsos. Leio **sem ver** a coluna `trust`.

### Critérios

1. Avisos `firm`: no máximo **8%** de falsos.
2. O mesmo, no máximo **8%**, sem `old_accent`, `old_hyphen` e `typo`, que são muitos e quase não erram. Só vale se sobrarem 30 avisos ou mais.
3. Os `firm` são pelo menos **40%** dos avisos.
4. A taxa de falsos dos `firm` é no máximo **metade** da dos outros.
5. Nos 180 artigos da v0.98, os avisos são os mesmos da v0.99.
6. O tempo do `diagnose` sobe no máximo **2%**, e a suíte inteira passa.

**Se 1 ou 4 reprovar, `trust` não sai no produto.** Se só o 2 ou o 3 reprovar, sai, e os documentos dizem o número. Não há segunda tentativa nesta versão.

Depois da medida, a leitura nova entra na contagem.

### Texto que nenhuma revista revisou

Leio também os avisos nos 40 arquivos Word públicos da [v0.99](../v0.99/PLAN.md#conferência), que são o texto como o autor deixou. Nenhum aviso deles foi visto até este commit. Se passarem de 200, sorteio 200 (semente 100). **Não é critério**: serve para dizer se a taxa muda com o tipo de texto. Esses avisos não entram na contagem de `record`, que é de texto revisado.

## O que isso não prova

- Quem lê é quem escreveu as regras.
- As leituras são de texto **já revisado**, onde quase não há descuido. Em texto que ninguém revisou, cerca de 1% dos avisos foram falsos, de qualquer tipo.
- `firm` não quer dizer certo. Quer dizer que o tipo errou pouco até aqui.

## Resultado da segunda leitura: arquivos Word públicos

40 arquivos, 225.320 palavras, 56 avisos, todos lidos.

| | Falsos |
|---|---:|
| `repeated_sentence` | 30 de 30 |
| todos os outros tipos | **0 de 26** |

**A frase repetida errou sempre.** São formulários e modelos, em que a mesma instrução volta em cada parte. Depois da leitura, o programa passou a dar **um** aviso só quando quatro ou mais passagens se repetem, com o lugar das outras em `others`. Nos mesmos arquivos, os 30 viram 7. Isso não é medida nova.

Também corrigi dois avisos falsos de digitação achados em outros textos: palavra dentro de endereço de internet ("curva+de+uma+substncia") e "quinato", termo da química.

A conferência dos 180 artigos usa o código de antes dessas correções, o commit `695fcd9`.

### Com o agente

Quatro sessões, duas com a Skill da v0.99 e duas com a nova, no mesmo trecho inventado: 6 descuidos e 3 frases certas em que o programa ainda erra. As quatro acharam os 6 e não corrigiram nenhuma das 3. **Em trecho curto, `trust` não fez diferença**: três das quatro nem rodaram o `diagnose`. A utilidade em texto longo não foi medida com agente.

## Resultado da conferência

180 artigos novos, 992.676 palavras, 322 avisos, todos lidos em ordem sorteada, sem ver o tipo nem o `trust`. **14 falsos (4,3%).**

| | Falsos | Taxa |
|---|---:|---:|
| `firm` | 3 de 194 | **1,5%** |
| `check` | 5 de 88 | 5,7% |
| `unmeasured` | 6 de 40 | 15,0% |
| os dois últimos juntos | 11 de 128 | 8,6% |

| Critério | Resultado |
|---|---|
| 1. `firm` com no máximo 8% de falsos | passou: 1,5% |
| 2. o mesmo sem os três tipos mais comuns | **não julgado**: sobraram 28 avisos, e o plano pedia 30. Nenhum dos 28 era falso |
| 3. `firm` em pelo menos 40% dos avisos | passou: 60% |
| 4. taxa dos `firm` no máximo metade da dos outros | passou: 1,5% contra 8,6% |
| 5. mesmos avisos da v0.99 | passou |
| 6. tempo e suíte | passou: cerca de 1% a mais |

**Poucos artigos têm muitos avisos.** Um artigo com "freqüência" vinte vezes conta vinte acertos. Sem os cinco artigos com mais avisos, são 3 falsos em 113 `firm` e 11 em 123 dos outros. Contando cada tipo uma vez por artigo, 3 de 71 e 10 de 109. A diferença continua acima do dobro nos dois casos.

**A taxa geral caiu, mas isso não estava em prova.** Sem `old_accent` e `typo`, são 11 de 194 (5,7%), contra 15,2% na v0.98. Parte vem das correções daquela versão. Outra parte pode ser só o sorteio, porque estes artigos têm mais grafia antiga e mais erro de leitura óptica. O limite de 8% continua como o alvo que reprovou três vezes, até uma leitura que o ponha em prova.

**Depois da medida**, a leitura entrou na contagem: são agora 2.013 avisos lidos e 186 falsos. Com isso, `pronoun_place` e `impersonal_se` passam a `firm`, e quatro tipos saem de `unmeasured` para `check`.

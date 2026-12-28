# Plano da v0.68: "bom censo", "a medida que", "devem haver", "dois pão"

Aberta em 27/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência. Parte da v0.66: a [v0.67](https://github.com/Soturine/VozNativa/blob/evolution/v0.67/docs/releases/v0.67/PLAN.md), que tentou a falta de acento, reprovou duas vezes e fechou sem versão.

## O defeito

Escrevi 132 frases inventadas com trocas de palavras parecidas, conectivos, concordância e pontuação que livros escolares corrigem. A v0.66 deixava passar 107.

## A mudança

Tudo é **sugestão**: nada muda sozinho. As regras ficam em `voznativa/nearwords.py`.

| Regra | Exemplo | Sugere |
|---|---|---|
| `near_word` | "bom censo", "risco eminente", "infligiu a lei", "em cheque" | "senso", "iminente", "infringiu", "xeque" |
| `connective` | "a medida que", "haja visto", "nem se quer", "as vezes" | "à medida que", "haja vista", "sequer", "às vezes" |
| `haver_modal` | "devem haver outros" | "deve" |
| `verb_first` | "falta dois parafusos" | "faltam" |
| `number_noun` | "dois pão", "eles próprio" | "dois pães", "próprios" |
| `pronoun_case` | "veio para eu." | "mim" |
| `gram_gender` | "duzentas gramas", "meio-dia e meio" | "duzentos", "meia" |
| `hour_verb` | "já é duas horas" | "são" |
| `subject_comma` | "O dono da padaria, chegou cedo" | sem a vírgula |

A forma "se ele vim" entra na regra `future_subjunctive`, que já existe.

Cada regra pede um contexto que decida o caso: "censo" só é acusado em "bom censo", "censo crítico" e parecidos. Onde há grafia antiga por perto, cinco delas se calam.

**No `compare`**, a leitura das formas achou um defeito: "haja visto que" contava como causa e "haja vista que", a forma certa, não. Quem corrigia via o texto reprovado. Agora as duas contam. "Senão houver verba" passa a ser lido como "se não houver": antes, tirar essa condição só gerava uma pergunta, e agora reprova.

## Desenvolvimento

258.511 parágrafos e textos já lidos em outras rodadas: 713 achados. Li 110 dos 368 de `connective` e todos dos outros tipos. O que estava errado virou exceção ou caso de teste.

`pronoun_case` e `hour_verb` não acharam nada nesses textos, e `gram_gender` achou dois. São erros de fala e de escola, raros na Wikipédia.

**Quanto as regras veem.** Pus um descuido por vez em textos publicados corretos (`reach`):

| Regra | Vê |
|---|---|
| `near_word` | 35 de 40 |
| `connective` | 97 de 150 |
| `haver_modal` | 51 de 57 |
| `verb_first` | 10 de 15 |
| `number_noun` | 127 de 150 |
| `subject_comma` | 104 de 150 |

O tempo do `diagnose` subiu 0,7% na mediana de seis medidas.

## Conferência

Depois deste commit, `v068_nearwords.py collect --split conf` percorre as páginas de número par dos artigos 1629225 a 2880804 e 5024909 a 6524908 e das páginas de conversa até 4946062, da Wikipédia de 01/12/2026. Outras rodadas usaram esses arquivos para outras regras; fica de fora toda página de que elas guardaram algum trecho, nos dois formatos de número de página. Leio até **40** achados de cada tipo e fonte, um por página.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`, as páginas ímpares).
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos, e a página das regras diz que a medida é pequena. Tipo sem nenhum achado: sai.
3. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação, em pelo menos 1.700 formas. Se a primeira metade não der tantas, a segunda entra só para isso.
4. Achado da versão anterior que some sem outro no lugar: **zero**.
5. Tempo do `diagnose`: no máximo **5%** a mais, na mediana de seis medidas, três em cada ordem.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Um achado é errado quando a frase estava certa ou quando a forma oferecida não serve ali. Trecho em outra língua ou citado conta como errado se a regra o acusa e a frase estava certa na língua dela. Nome de campo de ficha acusado conta como errado.

## Resultado da primeira tentativa: cinco tipos passaram, três reprovaram, um saiu

13.621 parágrafos novos. Li 361 achados.

| Tipo | Errados | | Resultado |
|---|---|---|---|
| `connective` | 0 de 80 | 0% | passa |
| `haver_modal` | 0 de 36 | 0% | passa |
| `near_word` | 5 de 54 | 9% | passa |
| `subject_comma` | 9 de 80 | **11%** | **reprova** |
| `number_noun` | 10 de 80 | **12,5%** | **reprova** |
| `verb_first` | 4 de 29 | **14%** | **reprova** |
| `pronoun_case`, `hour_verb` | 0 de 1 cada | — | passam pelo critério 2, com medida mínima |
| `gram_gender` | nenhum achado | — | sai |

Nenhum achado anterior sumiu. Das 1.063 formas aplicadas, o `compare` reprovou duas fora de citação: "senão me engano", que ele não lia como "se não me engano", e "dois visto que", em que o achado já era errado. O critério 3 também não passou.

### Segunda tentativa, congelada antes de colher os textos novos

Li também os outros 655 achados da primeira coleta, que passa a ser texto de desenvolvimento. O que mudou:

- **`verb_first`** cala diante de infinitivo ("só falta os donos assinarem"), de "depois" ("só ocorreu dois anos depois") e de "o que aconteceu as empresas", em que falta a crase, não o plural.
- **`number_noun`** cala quando o número pertence à palavra anterior ("fase dois ano 2035", "top dez britânico"), quando a palavra seguinte é estrangeira ("cinco pole positions") e em "considerado por muitos fundamental". Em "chegou em quatro lugar" o aviso diz que o ordinal é "quarto".
- **`subject_comma`** cala quando o particípio não concorda com o suposto sujeito ("as ruas da vila, foram encontrados três gatos") e quando a frase abre com preposição ("a alguns padeiros, foi oferecido", "a priori").
- **`near_word`** cala em "concerto no telhado" e "tráfico de carros roubados".
- O `compare` lê "senão me engano" como "se não me engano".
- `gram_gender` saiu do programa.

Os textos novos são as páginas ímpares dos mesmos arquivos (`--split second`), fora as que alguma rodada já guardou, a primeira coleta inclusive. Leio até 40 achados de cada tipo e fonte, de todos os tipos. **Os critérios não mudam**, e um tipo que passou na primeira e reprovar nesta também sai. Para o critério 3, contam as formas das duas metades, aplicadas com o programa corrigido: na segunda metade, que ninguém leu, tem de ser zero.

## Resultado da segunda tentativa: seis tipos ficam, um sai

13.006 parágrafos novos. Li os 340 achados sorteados.

| Tipo | Errados | | Resultado |
|---|---|---|---|
| `connective` | 2 de 80 | 2,5% | passa |
| `haver_modal` | 0 de 25 | 0% | passa |
| `near_word` | 3 de 61 | 5% | passa |
| `number_noun` | 3 de 77 | 4% | passa; na primeira errava 12,5% |
| `verb_first` | 2 de 25 | 8% | passa; na primeira errava 14% |
| `pronoun_case` | 0 de 1 | — | passa pelo critério 2, com medida mínima |
| `hour_verb` | não apareceu | — | fica com um caso ao todo, da primeira coleta |
| `subject_comma` | 8 de 71 | **11%** | **sai** |

Em `subject_comma`, dois dos oito são duvidosos ("este tensor entretanto, tem" e "esse sim, pode"). Contei-os como erro: regra que só passa com leitura generosa não passa. Os outros seis são "a diferença da UCI, permite", em que falta a crase; "a mim, fica parecendo"; "estas bloqueado, precisa respeitar"; "nossa errei, não era"; "carece de fontes, é parcial"; e "o hino, foi eu que redigi". A regra pode voltar em outra versão, com outros textos.

Nenhum achado anterior sumiu. Das formas aplicadas, o `compare` reprovou 17, duas delas fora de citação: "duas vez" → "duas vezes" e "seis ponto" → "seis pontos". Ele só lia a unidade no plural, e por isso via um número sumir e outro aparecer. Agora lê as duas. **O critério 3 ainda não passou.**

Depois da leitura, "chefe da seção de cinema", "quando isso não ocorreu as mesmas saíram", "já basta as empresas não ajudar" e "cinco inicial:" deixaram de ser acusados.

**Avisos repetidos.** Em 39 dos 269 achados dos tipos que ficam, a v0.66 já avisava no mesmo lugar: em 36, como "alguns trecho", sem dizer a forma certa; em três, "risco eminente", já com ela. O programa dava os dois avisos. Agora dá um só, com a forma. Sem esses 39, os erros são 3 em 41 de `number_noun` (7%) e 3 em 58 de `near_word` (5%): os dois continuam dentro do limite.

**Terceira medida, só das formas**, congelada antes de colher: os artigos 105696 a 1629224 e 2880805 a 5024908, fora as páginas de rodadas guardadas (`--split forms`). As próprias regras escolhem os parágrafos, e ninguém lê os achados. O `compare` não pode reprovar nenhuma forma fora de citação, em 1.700 ou mais. Os outros critérios já estão decididos e não mudam.

**Resultado da terceira medida: ainda não.** Em 11.925 parágrafos houve só 1.310 formas, menos que as 1.700 pedidas, e o `compare` reprovou duas fora de citação. Em "estes dois fruto do seu casamento" o achado é que era errado: faltava uma vírgula, não o plural. A regra agora cala antes de "fruto de", "resultado de" e "parte de". Em "duas vez um contra o outro", ele tomava "um" por continuação do número; isso só vale para "ponto" ("dois ponto cinco").

**Quarta medida**, igual à terceira, em outros textos (`--split forms2`): o segundo arquivo de páginas de conversa e os artigos 1 a 105695 e 6524909 a 8024908. O critério não muda.

**Resultado da quarta medida: nenhum erro, mas formas de menos.** Em 29.784 parágrafos houve 810 formas. O `compare` reprovou 15, todas dentro de citação. O critério pede 1.700, e as 1.310 da terceira medida não entram na soma: o programa foi corrigido depois dela.

**Quinta medida**, congelada antes de colher, para completar a quarta (`--split forms3`). Os artigos e as páginas de conversa acabaram. Os textos agora são as páginas de debate, de projeto e de usuário dos mesmos arquivos, que nenhuma rodada desta versão usou. As regras e o `compare` são os mesmos da quarta. Somadas, as duas precisam ter 1.700 formas, com **zero** reprovada fora de citação. Se houver uma, a soma recomeça.

**Resultado da quinta medida: ainda não.** Em 14.388 parágrafos houve 3.593 formas, e o `compare` reprovou três fora de citação. Em duas, "senão" estava no lugar de "se não" numa frase que já tinha um "não", e ele contava as duas negações como uma. Na terceira, tomava o "AS" de "AS vezes o que parece" por uma sigla. As duas leituras estão corrigidas, e **a soma recomeça**.

Procurar um defeito raro por medida não ia acabar. Antes da próxima, fiz duas coisas com textos já lidos:

- pus 9.812 descuidos, um por vez, em textos certos, e apliquei a forma que a regra oferecia em 4.968 deles: nenhuma reprovada fora de citação;
- reapliquei, com o programa corrigido, as 7.204 formas das cinco coletas: também nenhuma.

O ramo recebeu também as últimas correções da v0.66.

**Sexta medida**, congelada antes de colher (`--split forms4`): todas as páginas, também as de conversa e de projeto, dos projetos irmãos da Wikipédia em português (Wikilivros, Wikisource, Wikcionário, Wikiversidade, Wikiquote e Wikivoyage), na versão de 01/12/2026. Fica de fora todo parágrafo que alguma rodada guardou. O critério é o mesmo: 1.700 formas ou mais, **zero** reprovada fora de citação.

**Resultado da sexta medida: passou**

Em 14.090 parágrafos dos projetos irmãos houve 2.069 formas. O `compare` reprovou 50, todas dentro de citação.

### Qualificação

| critério | limite | resultado |
|---|---|---|
| 1. achados errados, por tipo | 10% | o pior dos que ficam tem 8% |
| 2. tipo com menos de dez achados | todos certos | `pronoun_case` (2) e `hour_verb` (1) |
| 3. forma oferecida que faz o `compare` reprovar, fora de citação | zero | duas em cada uma das três primeiras medidas e três na quinta, corrigidas; **zero** na sexta, em textos novos |
| 4. achado da versão anterior que some | zero | zero |
| 5. tempo do `diagnose` | +5% | 1,8% (mediana de seis medidas) |
| 6. suíte inteira; nada corrigido sozinho | — | passa |

## O que isso não prova

- Quem leu os achados foi o agente que escreveu as regras; não houve revisão de outra pessoa.
- Os textos são da Wikipédia, artigos e páginas de conversa. Redação de escola, e-mail e rede social não foram medidos.
- As regras calam mais do que acusam: das 132 frases inventadas, 60 ainda passam.

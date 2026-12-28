# Plano da v0.66: "se ele propor", "tinha chego", "foram realizado"

Aberta em 27/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O defeito

Escrevi 152 frases inventadas com as formas que os livros escolares dão como erradas. A v0.65 apontava 15. Junto vai o item N32 da fila, o particípio sem o plural ("foram realizado"), que saiu da v0.65 por errar 12,5%.

## A mudança

Tudo é **sugestão**: nada muda sozinho. As regras ficam em `voznativa/forms.py`.

| Regra | Exemplo | Sugere |
|---|---|---|
| `future_subjunctive` | "se ele propor", "quando você ver" | "propuser", "vir" |
| `short_participle` | "tinha chego" | "chegado" |
| `meio_adverb` | "está meia aberta" | "meio" |
| `needed_agreement` | "é necessário a presença" | "necessária" |
| `impersonal_se` | "tratam-se de casos" | "trata-se" |
| `cujo_article` | "cujo o autor" | "cujo" |
| `entre_mim` | "entre eu e ele" | "mim" |
| `ago_twice` | "há dois dias atrás" | "há dois dias" |
| `word_division` | "oque", "a cima", "por tanto," | "o que", "acima", "portanto" |
| `word_form` | "degrais", "cidadões", "lêm" | "degraus", "cidadãos", "leem" |
| `singular_accent` | "a caixa contêm" | "contém" |
| `hour_crase` | "das 8h as 18h" | "às" |
| `crase_aquele` | "a aquela rua" | "àquela" |
| `male_crase` | "à respeito de" | "a" |
| `why_form` | "Você saiu porque?", "o porque da pressa" | "por quê", "porquê" |
| `onde_aonde` | "não sei aonde está" | "onde" |
| `verb_government` | "assistir o jogo", "prefiro chá do que café" | "ao" |
| `attached_agreement` | "segue anexo as fotos" | "seguem anexas" |
| `look_alike` | "mandato de prisão", "mal estado" | "mandado", "mau" |
| `participle_number` (N32) | "foram vendido", "foi realizada duas reuniões" | "vendidos", "foram realizadas" |

- `participle_number` agora só acusa palavra que vem de um verbo; "eram calçado" e "são moderada a fortemente" ficam. Em "estão tentado ajudar" o aviso aparece sem forma, porque pode ser "tentando".
- Regência (`verb_government`), "há … atrás", "é necessário a" e o particípio são variantes comuns da fala: em registro informal, o plano de revisão não as trata como erro.
- Onde a escrita antiga usava a forma ("em quanto", "de vagar", "à respeito"), a regra se cala se há grafia antiga por perto.
- Palavra com maiúscula no meio da frase pode ser título ("a canção Aonde Está Você"): sem aviso ou sem forma.

**No `compare`**, três formas certas eram lidas como mudança de sentido, e foram corrigidas: "porque" que abre ou fecha uma pergunta pede uma causa, não a afirma; "devido àquela obra" continua a ser causa; "oque preciso" já dizia necessidade.

## Desenvolvimento

12.645 parágrafos dos projetos Wikimedia, de artigos e de páginas de conversa: cerca de 6.000 achados. Li até 45 de cada tipo, e o que estava errado virou exceção e caso de teste. Nos 6.928 textos publicados que o projeto já leu, o `diagnose` mostra 55 achados destas regras, e li todos. Um oferecia a forma errada: "em relação há 14 dias atrás", que agora vira "a 14 dias atrás". Outro acusa o "aonde" de uma crônica antiga. Mais vinte, quase todos da escrita antiga, ficam em silêncio por terem a grafia da época por perto.

Aplicadas uma a uma nos textos de desenvolvimento, as formas fazem o `compare` reprovar só dentro de citação e num caso de maiúscula solta ("OqUe").

**Quanto as regras veem.** Pus um descuido por vez em textos publicados corretos (`reach`):

| Regra | Vê |
|---|---|
| `participle_number` | 141 de 150 |
| `future_subjunctive` | 6 de 8 |
| `cujo_article` | 148 de 150 |
| `needed_agreement` | 20 de 38 |
| `impersonal_se` | 130 de 131 |
| `singular_accent` | 35 de 150 |
| `hour_crase` | 32 de 147 |
| `crase_aquele` | 113 de 113 |
| `ago_twice` | 123 de 150 |
| `word_division` | 142 de 150 |
| `why_form` | 13 de 17 |
| `onde_aonde` | 78 de 87 |

`singular_accent` e `hour_crase` veem pouco de propósito: acusam só quando o sujeito está junto do verbo, ou quando a frase mostra que se fala de horas.

## Conferência

Depois deste commit, `v066_forms.py` procura os padrões nos artigos 4380805 a 5024908 da Wikipédia de 01/12/2026 e em páginas de conversa. Fica de fora toda página de que as rodadas v0.55 a v0.65 colheram algum trecho. `sample` sorteia, um por página, até **20** achados de cada tipo e fonte. São vinte tipos, e leio todos os sorteados.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`).
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos, e a página das regras diz que a medida é pequena.
3. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação, em pelo menos 1.700 formas. Se a primeira parte não der tantas, a segunda metade dos mesmos arquivos entra só para isso.
4. Achado da versão anterior que some sem outro no lugar: **zero**.
5. Tempo do `diagnose`: no máximo **5%** a mais, na mediana de seis medidas, três em cada ordem.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Um achado é errado quando a frase estava certa ou quando a forma oferecida não serve ali. Trecho em outra língua ou citado conta como errado se a regra o acusa e a frase estava certa na língua dela.

### Emenda, antes de ler os achados

A colheita deu 1.791 parágrafos, todos de páginas de conversa: a v0.55 tinha colhido trechos de todas as páginas daquele arquivo de artigos, e a exclusão não deixou nenhuma. Sem ter lido nenhum achado, só as contagens, troquei o arquivo: os artigos vêm de 6524909 a 8024908 (`--split third`), fora as páginas que as rodadas v0.57 a v0.65 já colheram. As formas não chegaram a 1.700, então a segunda metade das conversas entra só para o critério 3, como previsto. Os critérios não mudaram.

## Resultado da primeira tentativa: 18 tipos passaram, dois reprovaram

1.791 parágrafos de conversa e 2.836 de artigos. Li 482 achados.

| Tipo | Conversa | Artigos | Errados | Resultado |
|---|---|---|---|---|
| `male_crase` | 0 de 20 | 0 de 20 | 0% | passa |
| `needed_agreement` | 0 de 20 | 0 de 16 | 0% | passa |
| `impersonal_se` | 0 de 20 | 0 de 13 | 0% | passa |
| `cujo_article` | 0 de 20 | 0 de 4 | 0% | passa |
| `future_subjunctive` | 0 de 15 | 0 de 3 | 0% | passa |
| `ago_twice` | 0 de 20 | 1 de 20 | 2,5% | passa |
| `onde_aonde` | 0 de 20 | 1 de 20 | 2,5% | passa |
| `word_form` | 0 de 11 | 1 de 14 | 4% | passa |
| `verb_government` | 0 de 20 | 2 de 20 | 5% | passa |
| `word_division` | 0 de 20 | 2 de 20 | 5% | passa |
| `singular_accent` | 0 de 11 | 2 de 20 | 6,5% | passa |
| `hour_crase` | 0 de 3 | 1 de 11 | 7% | passa |
| `look_alike` | 0 de 20 | 3 de 20 | 7,5% | passa |
| `crase_aquele` | 2 de 4, na versão anterior da regra | 1 de 11, já na corrigida | 9% na corrigida | passa |
| `short_participle` | 0 de 1 | 0 de 1 | dois casos | passa pelo critério 2, com medida pequena |
| `why_form` | 0 de 20 | 5 de 15 | **14%** | **reprova** |
| `entre_mim` | 0 de 3 | 2 de 6 | **2 de 9** | **reprova** (menos de dez casos, e nem todos certos) |
| `meio_adverb`, `attached_agreement`, `participle_number` | — | — | nenhum caso | sem medida |

Os números 33 e 238 da lista de conversa são os dois errados de `crase_aquele`.

O que errava em `why_form`: "o porquê da demora", que está certo, era acusado, e a forma oferecida era igual à do texto; "Porque se chove, como…" é resposta, não pergunta. Em `entre_mim`: "a distinção entre eu e o outro", em que "eu" é um substantivo.

### Segunda tentativa, congelada antes de ler os textos novos

- `why_form` cala quando a forma já é a certa, e não toma por pergunta o "Porque eu…" e o "Porque se…".
- `entre_mim` cala diante de "o outro", "o mundo", e depois de "distinção" ou "fronteira", e em título.
- Em oito outros tipos, saíram os casos errados que a leitura mostrou: "ouve música", "o comprimento das penas", "depois de vagar", "Aonde você está indo?", "maiores que isso têm". Das 5h "à" 1h, e não "às".

**Por que três tipos não apareceram.** `participle_number` por defeito da coleta: a exclusão tira toda página de que a v0.65 colheu algum trecho, e a v0.65 colhia justamente as que têm "foram realizado". Não sobrava nenhuma. Para `meio_adverb` e `attached_agreement` essa explicação não vale, porque a v0.65 não colhia "meia cansada" nem "segue anexo": são só raros nestas fontes.

Os textos novos, que ninguém leu para estas regras:

- a segunda metade das páginas de conversa (`--split second`);
- os artigos 105696 a 513712, só as páginas de número par (`--split fourth`). Este arquivo não é inédito: as versões 0.31, 0.32, 0.34, 0.37 e 0.40 o usaram para outras regras, e a terceira medida da v0.65 aplicou formas nele, sem leitura. Já não há arquivo de artigos que nenhuma rodada tenha aberto. Ficam de fora as páginas das coletas guardadas da v0.37 e as desta versão; as da terceira medida da v0.65 ficam dentro, senão `participle_number` sumiria de novo.

Leio os achados sorteados de todos os tipos, até 20 de cada tipo e fonte. `why_form`, `entre_mim`, `participle_number`, `meio_adverb` e `attached_agreement` ficam ou saem por eles, pelos critérios 1 e 2, que não mudam. Se outro tipo passar de 10% nestes textos, também sai.

## Resultado da segunda tentativa: 17 tipos passaram, três saíram

2.444 parágrafos novos de conversa e 190 achados de artigos. Li os 273 sorteados da conversa e os 190 dos artigos.

| Tipo | Conversa | Artigos | Resultado |
|---|---|---|---|
| `why_form` | 0 de 20 | 0 de 5 | passa; na primeira errava 14% |
| `entre_mim` | 0 de 7 | — | passa pelo critério 2, com medida pequena |
| `participle_number` | — | 0 de 20 | passa |
| `needed_agreement` | 0 de 18 | 2 de 16 | 6%: passa |
| `word_form` | 1 de 13 | — | 8%: passa. O errado é um comentário que fala da própria palavra |
| `short_participle` | 0 de 1 | — | fica, com três casos ao todo |
| `ago_twice`, `cujo_article`, `future_subjunctive`, `hour_crase`, `impersonal_se`, `look_alike`, `male_crase`, `onde_aonde`, `singular_accent`, `verb_government`, `word_division` | 0 de 205 | 0 de 136 | passam |
| `crase_aquele` | 2 de 9 | 1 de 13 | **14%: sai** |
| `meio_adverb`, `attached_agreement` | nenhum | nenhum | **saem**: não apareceram em três coletas |

`crase_aquele` tinha passado na primeira, mas a regra desta tentativa vale para todos. O erro dela é tomar por preposição um "a" que sobrou: "é a aquela que coloquei".

Nenhum achado anterior sumiu. Das formas aplicadas, o `compare` reprovou uma fora de citação: "POrque", em que ele viu um nome sumir. Agora, com maiúscula solta no meio da palavra, o aviso sai sem forma.

**Terceira medida, só das formas.** O critério 3 pede zero em textos novos, e a correção veio depois da leitura. Aplico então as formas em textos que esta versão não usou, sem leitura. Tem de ser zero, fora de citação, em 1.700 formas ou mais. Tentei antes com 29.505 parágrafos que a v0.69 colheu para outras regras: só nove formas, nenhuma reprovada. Por isso `--split forms` percorre os artigos 1 a 105695 e 513713 a 2880804, e são as próprias regras que escolhem os parágrafos.

**Resultado da terceira medida: ainda não.** Em 3.150 parágrafos, o `compare` reprovou duas formas fora de citação. Em "estão ligado à influência", ele contava "estão ligados a" como relação e "estão ligado a" não; outros marcadores tinham o mesmo defeito no plural ("garantidos", "malsucedidas"), e foram corrigidos juntos. Em "levou a baixo dos preços" o achado é que era errado: a palavra é "baixa". A regra agora cala depois de "levar".

**Quarta medida**, igual à terceira, em outros textos: os artigos 2880805 a 6524908 (`--split forms2`). O critério não muda.

**Resultado da quarta medida: passou**

Em 2.921 parágrafos, apliquei as 2.951 formas que as regras oferecem. O `compare` reprovou 92, todas dentro de citação, onde ele deve reprovar mesmo. Fora de citação, nenhuma.

### Qualificação

| critério | limite | resultado |
|---|---|---|
| 1. achados errados, por tipo | 10% | o pior dos 17 que ficam tem 8% |
| 2. tipo com menos de dez achados | todos certos | `entre_mim` (7) e `short_participle` (3) |
| 3. forma oferecida que faz o `compare` reprovar, fora de citação | zero | uma na segunda conferência e duas na terceira medida, corrigidas; **zero** na quarta, em textos novos |
| 4. achado da versão anterior que some | zero | zero |
| 5. tempo do `diagnose` | +5% | +4,5% (mediana de seis medidas) |
| 6. suíte inteira; nada corrigido sozinho | — | passa |

## O que isso não prova

- Quem leu os achados foi o agente que escreveu as regras; não houve revisão de outra pessoa.
- Os textos são da Wikipédia, artigos e páginas de conversa. Redação de escola, e-mail e rede social não foram medidos.
- As regras calam mais do que acusam: a tabela "Quanto as regras veem" mostra o que passa.

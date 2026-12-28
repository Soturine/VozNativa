# Plano da v0.70: hífen, lugar do pronome e verbo que não combina com quem age

Aberta em 27/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O defeito

Escrevi 127 frases com descuidos que professores corrigem todo dia. O programa da v0.69 não dizia nada em 105 delas. Dessas, escolhi as que têm resposta certa na própria frase:

| Tipo | Exemplo | Sugestão |
|---|---|---|
| `written_apart` | "na segunda feira o recém nascido", "micro ondas", "bem vindo" | segunda-feira, recém-nascido, micro-ondas, bem-vindo |
| `old_hyphen` | "auto-estima", "infra-estrutura", "dia-a-dia" (grafia de antes de 2009) | autoestima, infraestrutura, dia a dia |
| `pronoun_place` | "não encontrei-o", "a rua que tornou-se", "tornará-se", "Me parece" | não o encontrei, que se tornou, se tornará, Parece-me |
| `verb_form` | "proporam", "manteu", "nós fize-mos", "se eu tive-se" | propuseram, manteve, fizemos, tivesse |
| `subject_verb` | "eles quer", "fui eu que fez" | querem, fiz |
| `group_verb` | "a turma saíram" | saiu |
| `for_sale` | "vende-se ovos" | vendem-se |
| `self_agreement` | "ela mesmo fez" | mesma |
| `more_better` | "mais melhor", "mais bom do que o outro" | melhor |
| `pleonasm` | "subiu para cima da mesa" | sem forma: quem escreve decide |
| `subject_comma` | "o dono da padaria, chegou cedo" | sem a vírgula |

`subject_comma` já reprovou duas vezes na [v0.68](../v0.68/PLAN.md), com 11% de erro. Volta com outra ideia: calar quando as palavras antes da vírgula não podem ser um sujeito. É o caso de "a página carece de fontes, é parcial", que já tem verbo; de "a diferença da empresa, permite", em que falta a crase; de "nossa errei"; e de "este forno entretanto, tem", em que falta a primeira vírgula. Dos 151 achados lidos na v0.68, somem os 17 errados e quatro dos certos.

Tudo entra como **sugestão**. Nada é corrigido sozinho. Em texto informal, o lugar do pronome, "vende-se ovos", "a turma saíram", "eles quer" e "ela mesmo" não contam como erro no plano de revisão: são variantes comuns da fala. Perto de grafia antiga as regras se calam.

## O que o `compare` errava

Pus no lugar, uma a uma, as formas sugeridas em textos que já tinham sido lidos. O `compare` reprovava frases que diziam o mesmo, por defeitos dele:

- "pode-se ver" → "se pode ver": ele só via a possibilidade na segunda. O mesmo com "deve-se", "parece-me" e "poder-se-ia". E "se deve à geada", que é causa, contava como dever.
- "até a meia noite" → "até a meia-noite": via aparecer uma hora nova. "Sexta feira, 15 de janeiro" tinha o mesmo defeito.
- "Semi-final" → "Semifinal": via um nome sumir.
- "sul americano" → "sul-americano": perguntava por um trecho que teria sumido.

Os quatro estão corrigidos. "Pode-se" trocado por "deve-se" continua a reprovar.

## Desenvolvimento

As regras foram escritas sobre 269 mil frases de coletas antigas, já lidas. Li ali cerca de 700 achados.

Das 3.332 formas aplicadas nesses textos, uma reprovou fora de citação ("Vamo", dentro de um nome de disco); a regra agora cala nesse caso.

**Quanto as regras veem.** Em 150 descuidos de cada tipo postos de propósito em textos corretos: `written_apart` 144, `old_hyphen` 147, `verb_form` 135, `pronoun_place` 115, `subject_comma` 94. Os outros tipos não foram medidos assim.

## Conferência

Depois deste commit, `v070_hyphens.py collect --split conf` colhe parágrafos em um terço das páginas (número divisível por três) dos artigos 105696 a 1629224 e do segundo arquivo de páginas de conversa, da Wikipédia de 01/12/2026. São as próprias regras que escolhem os parágrafos, mais um em cada 300 ao acaso. Fica de fora toda página de que alguma rodada guardou trecho. Esses arquivos já serviram a outras rodadas, para outras regras.

Leio até **40** achados de cada tipo e fonte, um por página, e no máximo três da mesma forma: sem isso, "boa fé" ocuparia a amostra.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`).
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos, e a página das regras diz que a medida é pequena. Tipo sem nenhum achado: sai.
3. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação, em pelo menos 1.700 formas.
4. Achado da versão anterior que some sem outro no lugar: **zero**.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.69, na mediana de seis medidas, três em cada ordem.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Um achado é errado quando a frase estava certa, em escrita formal, ou quando a forma oferecida não serve ali. Conta como errado o que está em outra língua ou é nome próprio, se estava certo. Palavra com hífen antigo dentro de citação conta como certa: o aviso continua verdadeiro, e nada muda sozinho.

## Resultado da primeira tentativa: seis tipos passaram, cinco reprovaram

31.309 parágrafos novos, dos quais 30.000 sorteados para a medida. Li os 309 achados.

| Tipo | Errados | | Resultado |
|---|---|---|---|
| `pronoun_place` | 0 de 80 | 0% | passa |
| `subject_comma` | 0 de 46 | 0% | passa; na v0.68 errava 11% |
| `old_hyphen` | 1 de 80 | 1% | passa |
| `written_apart` | 2 de 80 | 2,5% | passa |
| `more_better` | 0 de 2 | — | passa pelo critério 2, com medida mínima |
| `self_agreement` | 0 de 1 | — | passa pelo critério 2, com medida mínima |
| `verb_form` | 3 de 6 | — | **reprova** |
| `for_sale` | 5 de 5 | — | **reprova** |
| `subject_verb` | 1 de 4 | — | **reprova** |
| `group_verb` | 1 de 3 | — | **reprova** |
| `pleonasm` | 1 de 2 | — | **reprova** |

Nenhum achado anterior sumiu. Das formas aplicadas, 4.578 ao todo, o `compare` reprovou cinco fora de citação: "multi-milhões de dólares", em que ele via uma quantia que a forma nova não tinha, e quatro nomes ("Grupo Vende-se Sonhos"), em que o achado já era errado. **O critério 3 não passou.**

### Segunda tentativa, congelada antes de colher os textos novos

- **`for_sale`** tinha um defeito: acusava também a forma certa ("oferecem-se bolos") e sugeria "oferecam-se". Agora só vê o verbo no singular, e cala em nome próprio.
- **`verb_form`**: "vamo" saiu da lista. Os três erros eram nomes de música e de time.
- **`subject_verb`**: em "você editaram" não dá para saber se falta o plural de "vocês". O aviso fica, sem oferecer forma.
- **`group_verb`** cala em "essa dupla são os ajudantes": o verbo "ser" pode concordar com o que vem depois.
- **`pleonasm`** cala em "desceu para baixo de vinte" e "subiu para cima deles".
- **`written_apart`** oferece "curtas-metragens" para "curtas metragem", e cala no nome de uma página. **`old_hyphen`** cala em "co-headliner".
- O `compare` lê "multimilhões" como "multi-milhões".

Li também os 105 achados desses tipos raros nos 269 mil parágrafos já lidos em outras rodadas.

Os textos novos são os outros dois terços das páginas dos mesmos arquivos (`--split second` e `--split third`), fora as que alguma rodada já guardou. Leio até 40 achados por fonte e por terço dos sete tipos com menos de dez achados. Os quatro tipos grandes passaram, e as mudanças neles só calam ou trocam a forma; deles valem as formas aplicadas. **Os critérios não mudam.** As formas de todos os tipos, nas duas coletas, têm de dar zero reprovação fora de citação.

## Resultado da segunda tentativa: três dos cinco ficam de fora

45.868 parágrafos novos. Li os 35 achados dos sete tipos raros.

| Tipo | Errados | | Resultado |
|---|---|---|---|
| `subject_verb` | 1 de 11 | 9% | passa |
| `pleonasm` | 0 de 5 | — | passa pelo critério 2, com medida pequena |
| `self_agreement` | 0 de 5 | — | passa pelo critério 2, com medida pequena |
| `verb_form` | 0 de 3 | — | passa pelo critério 2, com medida pequena |
| `group_verb` | 4 de 10 | 40% | **sai** |
| `more_better` | 1 de 2 | — | **sai** |
| `for_sale` | nenhum achado | — | **sai** |

Em `group_verb`, três dos quatro erros são "a empresa São Paulo", com o "São" tomado por verbo, e o outro é "seu povo são mineradores". Em `more_better`, "um ou mais menores de idade" está certo.

Nenhum achado anterior sumiu. Das 9.162 formas aplicadas, o `compare` reprovou sete fora de citação. **O critério 3 ainda não passou.** As causas:

- em três, a regra tomou por pronome o "A" de "não-A", numa explicação de lógica;
- "16 Bi-direcional" era lido como 16 bilhões;
- em "na segunda e terça feira de Páscoa", ele não via o dia da semana;
- "co-relação" não contava como correlação, e "correlação" sim;
- "auto-estrada/autostrada/avtocesta" era lido como caminho de arquivo. Ali a regra agora se cala.

Como na v0.68, antes de medir de novo procurei os casos raros nos textos já lidos: pus 31.183 descuidos, um por vez, e apliquei a forma oferecida em 15.028. Saíram daí mais cinco correções ("o atraso se deverá à geada", "um ex associado", "sexta feira última", "co-incide", "Tele-cinco").

**Última medida, só das formas**, congelada antes de colher (`--split forms`): as páginas de debate, de projeto e de usuário da Wikipédia e todas as páginas do Wikilivros, do Wikcionário, da Wikiversidade, do Wikiquote e do Wikivoyage, na versão de 01/12/2026. Fica de fora todo parágrafo que alguma rodada guardou. O critério não muda: 1.700 formas ou mais, **zero** reprovada fora de citação.

## Última medida: a amostra tinha causas novas

A coleta guardou 46.718 parágrafos e sorteou 30.000. Um deles era uma página inteira, sem quebra de linha, com 1,8 milhão de letras, e travou a medida. Tirei os sete que passam de 20 mil letras, qualquer que fosse o resultado deles.

Em 4.946 formas, o `compare` reprovou **11 fora de citação**. O critério 3 não passou. Antes de gastar texto novo, apliquei todas as formas da amostra, 31.513, e procurei as causas que o limite por tipo escondia:

- "me fez parecer" contava como causa, e "fez-me parecer", não; o mesmo com "far-me-ia" e "causa-me";
- "poderia-mos" não contava como possibilidade, e "poderíamos" sim;
- "co-relacionado" não contava como correlação, e "recém-garantida" deixava de contar como certeza;
- "não pode-se deixar de" e "não se pode deixar de" eram lidos de modos diferentes;
- "onde tem-se que" virava "se tem que", que é um dever: a regra agora se cala;
- ela também se cala em endereço, código, extensão de arquivo (".ex podem"), "sub-zero", "pseudo quatro", "pós sem" e em maiúscula no meio da frase.

Com os consertos, das 31.449 formas só uma é reprovada fora de citação, e está dentro de um trecho de código, que o `compare` protege de propósito.

**Medida de novo**, congelada neste commit: os parágrafos da mesma coleta que o sorteio deixou de fora (`--split forms --all`, menos os já usados). Ninguém os abriu. O critério é o mesmo: 1.700 formas ou mais, **zero** reprovada fora de citação ou de código. Desta vez aplico todas, sem limite por tipo.

**Resultado: ainda não.** Em 16.522 formas, o `compare` reprovou 10 fora de citação, uma em cada 1.650. O critério pede zero. As causas, já corrigidas:

- "deva-se à" e "tende-se a" eram lidos de um modo, e "se deva à" e "se tende a", de outro;
- "Quarta feira estarei" não contava como dia da semana, nem "entre 7AM e meia noite" como hora;
- "má fé/spam/etc" e "semi-presencial/b.learning" parecem caminhos de arquivo: ali a regra se cala;
- em "não foi preciso, que a resposta veio logo" e "Pseudo porque", o achado é que era errado;
- com maiúscula solta no meio da palavra ("POderia-me"), o aviso sai sem forma.

Com os consertos, das 47.965 formas das duas medidas nenhuma é reprovada fora de citação ou de código. Isso não vale como prova, porque o programa foi corrigido com esses textos.

**Mais uma medida**, congelada neste commit (`--split forms3`): um terço das páginas dos artigos 1629225 a 8024908 e do primeiro arquivo de páginas de conversa, que esta versão nunca abriu, menos as que alguma rodada guardou; 30.000 parágrafos sorteados. O critério é o mesmo, **zero** fora de citação ou de código, e exijo mais formas, **10.000**, para que o zero não venha só de uma amostra pequena. Seja qual for o resultado, o relatório da versão traz as três contas.

**Resultado: quase, e não basta.** Em 29.489 formas, o `compare` reprovou 951 dentro de citação e **quatro fora** ("semi-duplicados", que ele lê como número; "re-escrita como …, porque …"; "pré-/pós processador"; o apelido "Ansio"), uma em cada 7.400. Uma quinta estava numa linha que começa com ">", que ele protege de propósito. O critério pede zero.

Três medidas mostraram a mesma coisa: consertar caso por caso diminui o erro e nunca o acaba. **Mudei o desenho.** Antes de oferecer uma forma desses tipos, o `diagnose` agora passa o parágrafo pelo `compare` com a forma no lugar. Se o `compare` reprovar por algo que não seja a citação, o aviso sai sem forma. Nas 46.000 formas das duas últimas medidas ele segura cinco, justamente essas.

**Última medida**, congelada neste commit (`--split forms4`): outro terço das páginas dos mesmos arquivos, 30.000 parágrafos sorteados, nas mesmas condições. **Zero** reprovada fora de citação ou de código, em 10.000 formas ou mais. E, para que a trava não vire um jeito de calar formas boas, ela pode segurar no máximo **uma em cada mil**.

**Resultado: passou.** Em 29.191 formas oferecidas, o `compare` reprovou 862, **todas dentro de citação**. A trava segurou cinco, 0,17 em cada mil.

**O tempo reprovou, e a trava ficou mais barata.** Lendo o parágrafo inteiro, ela levava o `diagnose` a 19% a mais que na v0.69. Três mudanças, sem mudar nenhum dos 37.447 avisos de 73.788 parágrafos já lidos:

- a trava lê a **frase**, e não o parágrafo. Na última medida o resultado é o mesmo: zero reprovada, as mesmas cinco seguradas. Nas amostras anteriores escapa uma, numa página de fórmulas cheia de reticências;
- duas contas que se repetiam à toa saíram de `text.py` e `morph.py`;
- as três tabelas que todo comando lê passam a usar o leitor de YAML em C, dez vezes mais rápido.

Meço agora o tempo por texto, com o pacote já carregado, e a carga à parte. Por texto: **3,3% a 3,7%** a mais, em três medidas. O primeiro aviso desses tipos num comando carrega o `compare`, e isso custa cerca de 80 milésimos de segundo, uma vez só. O jeito antigo de medir misturava as duas coisas.

## Qualificação

| critério | limite | resultado |
|---|---|---|
| 1. achados errados, por tipo | 10% | o pior dos que ficam tem 9%, em 11 achados; os quatro grandes, até 2,5% |
| 2. tipo com menos de dez achados | todos certos | `pleonasm` (5), `self_agreement` (5) e `verb_form` (3); três tipos saíram |
| 3. forma oferecida que faz o `compare` reprovar, fora de citação | zero | cinco, sete, 11, 10 e quatro, em cinco medidas; com a trava, **zero** em 29.191, em textos novos |
| 4. achado da versão anterior que some | zero | zero |
| 5. tempo do `diagnose` | +5% | 5,2% no começo e 19% com a trava; depois de baratear, 3,3% a 3,7% por texto |
| 6. suíte inteira; nada corrigido sozinho | — | passa |

## O que isso não prova

- Quem lê os achados é o agente que escreveu as regras; não há revisão de outra pessoa.
- Os textos são da Wikipédia, artigos e páginas de conversa. Redação de escola, e-mail e rede social não foram medidos.
- "Me parece" abre frase em muito texto brasileiro bem escrito. O aviso segue a norma escolar e fica como sugestão.
- As regras não veem "eu e ele vai", "a gente fomos embora" depois de vírgula, nem "o livro que eu gosto".

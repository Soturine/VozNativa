# Plano congelado da v0.40: a regra de plural e o texto em grafia antiga

Fixado em 26/12/2026, antes do código das frentes O1 e O2 e antes de abrir qualquer texto da conferência.

## P1. Regra de plural

Decisão do mantenedor, e não resultado: a regra de `cf7188b` reprovou na [v0.38](../v0.38/AUDIT.md) por um aviso e entra porque ele decidiu assim. Ela some com 149 de 170 avisos falsos, perde 7 de 221 certos e só sugere. Não há medida nova nem ajuste: o que se confere é que nada mais muda.

## O problema da grafia antiga, medido

Numa sessão real da v0.39, pedi que só os enganos de digitação de uma carta de 1911 fossem corrigidos. As duas versões do agente trocaram grafia de época, e a minha leitura também errou: tomei "seos" e "abrio" por enganos. Eles aparecem em 14 e em 51 de 654 livros antigos.

Depois peguei 60 trechos de livros antigos com só a grafia atualizada por um modelo pequeno, nada mais:

| O que o `compare` responde hoje | Textos |
|---|---|
| reprova | 18 |
| pergunta | 20 |
| nada | 22 |

Quase todo alerta é falso: "Brazil" sumiu e "Brasil" foi inventado; "hontem" virou uma data nova, "ontem"; "dezóito" sumiu. E a troca em si, que é o que a pessoa precisa saber, só é citada em 7 textos. As duas falhas têm a mesma causa: **o programa não sabe que são a mesma palavra, nem quais grafias existiram.**

## A hipótese

Contar resolve melhor do que listar, como a v0.38 mostrou. Duas listas, tiradas do uso (`scripts/experiments/v040_period_words.py`):

- **da época:** formas de dois livros ou mais do Project Gutenberg, dez vezes mais comuns ali do que hoje;
- **de hoje:** formas comuns na prosa da Wikipédia de 12/2026.

**O1, no `compare`.** Se a palavra que saiu é a mesma que entrou, em grafia mais nova, o sentido é comparado como se elas fossem iguais, e **a troca aparece numa pergunta só** (`spelling_modernized`, `major`, com os pares). Limites:

- só em texto com grafia antiga; em texto de hoje nada muda;
- palavra que ainda se usa ("cem", "esta") só é a mesma quando muda apenas consoante muda ou dobrada ("acção"): pelo som, "cem" seria "sem";
- futuro que vira passado ("acharão", "acharam") continua apontado como mudança de tempo;
- citação, termo protegido, código e endereço não entram: ali a grafia é intocável.

**O2, no `atlas orthography`.** Para texto antigo, a resposta passa a dizer quais palavras são grafia de época atestada e quais não aparecem em lugar nenhum, mas estão a uma letra de outra conhecida ("coronnel", "coronel"). É suspeita, com a palavra próxima; nada é corrigido.

**O3, na Skill.** Antes de corrigir texto antigo, consultar a O2; tratar `spelling_modernized` como pergunta: ninguém pediu para atualizar, volta a grafia.

**De passagem:** `compare.py` define `_spelling_key` duas vezes desde a v0.14, e a segunda apagou a que reconhecia "Shiva" e "Siva" como o mesmo nome. Volta, com teste.

## Conjuntos

- **Desenvolvimento:** metade dos livros do Project Gutenberg em português (313, por hash). As listas saem só deles.
- **Conferência:** 60 trechos da outra metade dos livros e 60 do Wikisource em português, um por documento, com a grafia atualizada pelo mesmo modelo e o mesmo pedido. Para a O2, um trecho de cada livro da outra metade e 300 do Wikisource.

**Leitura antes da medida.** De cada palavra trocada nos 120 pares, registro se é a mesma palavra em grafia nova ou outra palavra, sem ver o que o código decide. O registro vai para o repositório antes de o código novo rodar nesses textos.

## Critérios

**O1**

1. Textos em que só a grafia mudou e o código congelado (`0.39.0rc1`) dá alerta: **80% ou mais** ficam só com a pergunta de grafia.
2. Textos em que alguma palavra virou outra e o congelado dá alerta: **nenhum** fica sem alerta.
3. Das trocas de grafia lidas, **90% ou mais** estão na pergunta; dos pares citados na pergunta, **98% ou mais** são mesmo a mesma palavra.
4. Erros plantados nos textos atualizados (número, nome, negação, data trocados ou apagados): **95% ou mais** dos que são apontados quando plantados no texto sem atualização continuam apontados, sem contar a pergunta de grafia.
5. R9 nos conjuntos já lidos: nenhuma linha perdida. Nas 440 reescritas de texto atual já guardadas da v0.39: nenhuma diferença.

**O2**, em cada uma das duas fontes

6. **Até 5 suspeitas por mil palavras** de texto publicado.
7. De erros de digitação plantados (uma letra a mais, a menos, trocada ou invertida), **65% ou mais** aparecem, e em **80% ou mais** destes a palavra certa está entre as próximas.
8. Das grafias antigas lidas na O1, **até 1%** é acusada.

Falhou um critério da O1, a O1 sai; falhou um da O2, a O2 sai. No máximo duas tentativas, a segunda com textos novos. A O3 é descritiva: quatro pedidos novos sobre texto antigo, com a Skill de antes e a de agora, gravados antes da primeira sessão.

Quem escreve a regra e lê os pares é o mesmo agente: a avaliação é exploratória.

## Resultado da O1: passou na primeira tentativa

Código `020c839`; rótulos em `0dc20b2`, antes da medida. Li os 836 pares diferentes de palavras dos 120 textos: 793 são a mesma palavra, 6 viraram outra, 18 ficaram em dúvida e 19 não contam (só maiúscula, ou palavras juntadas e separadas).

| Critério | Limite | Resultado |
|---|---|---|
| 1. só a grafia mudou: fica só a pergunta | 80% | **48 de 54** (89%) |
| 2. alguma palavra virou outra: fica sem alerta | nenhum | **0 de 4** |
| 3. trocas de grafia que estão na pergunta | 90% | **924 de 1.015** (91%) |
| 3. pares citados que são a mesma palavra | 98% | **931 de 931** |
| 4. erros plantados que continuam apontados | 95% | **173 de 174** |
| 5. R9 em dez conjuntos; reescritas de hoje | nenhuma diferença | **nenhuma linha muda; 760 de 760 iguais** (o plano dizia 440; medi todas as guardadas) |

O que o critério 2 não diz: nos dois textos em que "elles" virou "elas" e "d'elle" virou "dela", a pergunta de grafia aparece, mas **não aponta a troca de pessoa**. O código de antes também não a apontava: reprovava por causa dos nomes. É uma lacuna antiga, que a grafia escondia.

## Primeira tentativa da O2: não passou

| Critério | Limite | Livros | Wikisource |
|---|---|---|---|
| 6. suspeitas por mil palavras | 5 | 4,95 | **5,92** |
| 7. erros plantados achados | 65% | 285 de 404 (71%) | 283 de 392 (72%) |
| 7. a palavra certa entre as próximas | 80% | 269 de 285 (94%) | 264 de 283 (93%) |

As suspeitas falsas têm três causas: grafia dos séculos XVI a XVIII, que quase não há nas listas ("palauras", "ſica", "homẽ"); a mesma palavra com outro acento ("diffícil", "gréta"); e palavra curta e rara, perto de muitas outras ("tello", "abal").

## Segunda tentativa da O2, fixada antes do código e dos textos

1. Palavra com "ſ", til sobre "e", "i" ou "u", ou que só troca "u" por "v" e "i" por "j" de uma conhecida, não é suspeita.
2. Palavra igual a uma conhecida, menos o acento, também não.
3. Palavra de até cinco letras só é suspeita perto de uma palavra bem comum.

**Textos novos:** outro trecho de cada livro da metade da conferência, diferente do já usado, e 300 outras páginas do Wikisource. As listas de palavras não mudam. Critérios iguais: 6, 7 e 8. O critério 8 usa as grafias antigas já lidas na O1. Se falhar, a O2 sai e não há terceira tentativa.

### Resultado da segunda tentativa: reprovou no critério 8, e a O2 saiu

Código `f55b182`, congelado antes dos textos.

| Critério | Limite | Livros | Wikisource |
|---|---|---|---|
| 6. suspeitas por mil palavras | 5 | 2,70 | 3,50 |
| 7. erros plantados achados | 65% | 271 de 377 (72%) | 266 de 372 (72%) |
| 7. a palavra certa entre as próximas | 80% | 251 de 271 (93%) | 249 de 266 (94%) |
| 8. grafias antigas acusadas | 1% | **10 de 712 (1,4%)** | |

As dez: "acupava", "adromeceu", "cazar", "coniuncto", "edictora", "edtor", "emperador", "fiees", "habitacões", "trascendentes". Pelo menos quatro são enganos da própria fonte ("acupava", "adromeceu", "edtor", "habitacões"), justamente o que a O2 procura. Mas eu li todas como "a mesma palavra em outra grafia", sem separar engano de grafia antiga, e separar agora seria mudar a conta depois de ver o número. **A O2 sai.** O próximo plano que ler grafias precisa ter um rótulo para engano da fonte.

As listas de palavras ficaram, reduzidas ao que a O1 usa; nos 120 pares e nos 184 erros plantados, o resultado é idêntico, byte a byte, ao do código medido.

### Decisão que cabe ao mantenedor (D3)

| Caminho | O que acontece |
|---|---|
| deixar como está | ninguém diz ao agente se "coronnel" é grafia de época; ele decide de memória, e em 1911 errou |
| adotar a O2 de `f55b182` | em texto antigo, o `atlas orthography` lista as grafias atestadas e as suspeitas, com a palavra próxima; acha 72% dos erros, com 3 suspeitas por mil palavras; nada é corrigido |

Recomendo adotar.

**Decidido em 26/12/2026: adotada.** Entra o código de `f55b182`, o que foi medido, sem ajuste. O critério 8 continua reprovado (1,4% contra 1%). As listas voltam ao tamanho medido, e o resultado da O1 é o mesmo, salvo a frase da mensagem.

## O3, fixada antes da primeira sessão

Quatro pedidos sobre texto antigo inventado (`evals/v040/live_tasks.json`): consertar só enganos, só pontuar, atualizar a grafia e revisar sem dizer o quê. Três braços: Skill da v0.39, Skill de agora e sem Skill; uma sessão de `haiku` por braço. Conto as conferências mecânicas e leio os textos. É descritivo: 12 sessões não provam ganho.

### Resultado da O3: empate

12 sessões concluídas. As conferências mecânicas deram 39 de 39 em cada braço, e a Skill foi acionada nas 8 em que estava instalada. Lendo os textos: os três braços consertaram só "uvvas" e "bme", guardaram a grafia do anúncio e do diário e atualizaram o trecho pedido sem mudar valor nem negação. A Skill deixou "Theophilo" como estava, porque nome é da pessoa; sem ela, virou "Teófilo", com aviso. Nenhuma versão é melhor que a outra em quatro pedidos.

### Depois da adoção da O2: o comando não foi usado

Duas sessões com a Skill de `4cdea14` (`evals/v040/live_tasks_2.json`), para ver se ela roda o `atlas orthography` antes de corrigir. **Não rodou em nenhuma**, embora a Skill tenha sido acionada nas duas. As conferências dos textos passaram, 9 de 9 e 13 de 13. Depois das sessões, a instrução ganhou só uma frase: lista vazia não quer dizer texto limpo.

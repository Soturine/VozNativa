# Plano da v0.42: a Skill em pedidos do dia a dia

Pedido do mantenedor, em 26/12/2026: abrir a v0.42 testando a Skill com textos reais.

## O que se viu antes de mudar

Textos públicos (Wikinotícias, SciELO, Global Voices) com seis pedidos comuns: corrigir, contar por e-mail, resumir, explicar para leigo, deixar mais claro, melhorar a redação. Sessões de `haiku`; outro modelo (`sonnet`) comparou os resultados sem saber de qual versão eram, nas duas ordens.

**No conjunto, a Skill protege.** Em 24 textos, o juiz apontou erro em 8 com a Skill da `0.41.0rc1` e em 16 com o modelo sozinho.

**Onde ela falha: pedido que faz outro texto a partir deste.**

| E-mails e resumos com a Skill da 0.41 (16 textos) | |
|---|---|
| Skill acionada | 7 |
| `compare` rodado | 0 |

Nos e-mails sobra frase que o original não sustenta: "se houver ações ou orientações, eu repasso", "achei curioso que…", "quem quiser pode manifestar apoio". Nos resumos, a ligação de causa inventada ("já que", "porque"). A palavra "resumir" não estava na descrição da Skill.

A primeira leitura do juiz contava detalhe como erro. A régua desta rodada só aponta erro que faria o leitor acreditar em algo falso, com os trechos citados, e só vale o que aparece em duas leituras do mesmo resultado.

## O que muda

Só o `SKILL.md`; o motor não muda.

- **Descrição:** cita "resumir" e "transformar um texto em e-mail ou mensagem".
- **"O essencial":** um parágrafo para esses pedidos. "**Sem lastro, sem frase**": cada frase precisa de um trecho do original que a sustente, e cada ligação de causa também. Depois, um `compare`, para consertar só fato mudado, sem voltar às palavras do original para calar alerta.

Três redações foram testadas no desenvolvimento. A primeira fez a Skill ser acionada, mas ainda deixou opinião em 2 de 4 e-mails, e saiu. A segunda trouxe o lastro. A terceira, congelada aqui, incluiu a ligação de causa: Skill acionada em 16 de 16 e `compare` em 11 de 16. **Nos resumos, o desenvolvimento não mostrou menos erros.**

## Conferência

Textos da metade reservada, com os pedidos escritos de outro jeito: 20 e-mails, 20 resumos, 10 explicações para leigo e 6 de cada um dos outros três pedidos. São 68 textos, uma sessão por texto com a Skill da `0.41.0rc1` e uma com a deste commit. Sorteio só depois deste commit; troco apenas texto que não esteja em português ou esteja quebrado, e registro antes da primeira sessão.

Os erros confirmados nas duas leituras vão para uma folha embaralhada, sem a versão. Eu marco cada um como real ou não, e se é frase sem lastro (conselho, opinião, promessa, conclusão), **antes** de contar por versão.

### Critérios

1. E-mails e resumos com a Skill nova: acionada em **36 ou mais de 40**, e `compare` rodado em **20 ou mais**.
2. E-mails com frase sem lastro: **no máximo metade** dos da Skill antiga. Se a antiga tiver menos de 3, não há o que provar, e o critério reprova.
3. Textos com erro real em e-mail, resumo e leigo, somados: **não mais** que com a antiga.
4. Corrigir, clarear e melhorar (18 textos): no máximo **um a mais** com erro real, e o `compare` em no máximo **uma sessão a menos**.
5. Preferência do juiz, somados os 68: a nova **não perde** para a antiga.
6. Resumos com no máximo três frases, como o pedido manda: no máximo **um a menos** que com a antiga.

Se um critério falhar, a mudança sai ou tem uma segunda tentativa, com textos novos. Sessão que não termina conta como falha no critério 1.

O que isso não prova: um modelo escreve e outro, da mesma família, aponta os erros; quem escreveu a instrução escreveu os pedidos e classifica a folha.

### Sorteio, registrado antes da primeira sessão

Usei os primeiros de cada sorteio. Só os textos para clarear precisaram de troca: seis dos sete sorteados traziam trechos em outra língua. Entraram os cinco primeiros de um segundo sorteio que estavam inteiros em português.

mail: `nt-0008`, `n16-0095`, `n6-0084`, `n4-0036`, `news-0034`, `n14-0004`, `n14-0025`, `lq-0012`, `n17-0036`, `n15-0118`, `n15-0020`, `n10-0106`, `lq-0050`, `n12-0026`, `n10-0096`, `lq-0044`, `xp-0048`, `n8-0087`, `n10-0089`, `n5-0112`; short: `mr-0030`, `nq-0014`, `n10-0014`, `n11-0040`, `lq-0016`, `n11-0012`, `mr-0019`, `n7-0104`, `lq-0020`, `fb-0051`, `n12-0021`, `mq-0040`, `n7-0065`, `n16-0043`, `n5-0095`, `mr-0038`, `n9-0021`, `n13-0061`, `xp-0062`, `nt-0057`; lay: `sci-0067`, `s12-0112`, `s5-0072`, `s9-0101`, `s9-0119`, `sci-0054`, `s4-0101`, `sf-0089`, `s7-0108`, `sg-0021`; clear: `xg-0072`, `xg-0067`, `xg-0026`, `xh-0056`, `xh-0036`, `xg-0047`; fix: `n15-0094`, `n12-0039`, `n10-0046`, `nf-0004`, `nt-0036`, `news-0019`; prose: `sci-0053`, `s7-0094`, `s5-0101`, `s12-0114`, `s5-0096`, `s7-0109`.

### Resultado da primeira tentativa: reprovou nos critérios 1, 2, 3 e 5

| Critério | Limite | Skill antiga | Skill nova (`889769d`) | |
|---|---|---|---|---|
| 1. e-mails e resumos: acionada / `compare` | 36 / 20 de 40 | 18 / 13 | **21 / 18** | **reprovou** |
| 2. e-mails com frase sem lastro | metade da antiga, que precisa ter 3 | 1 | 0 | **reprovou**: não há o que provar |
| 3. textos com erro real (e-mail, resumo, leigo) | não mais | 5 | **8** | **reprovou** |
| 4. corrigir, clarear, melhorar: erro real / `compare` | 1 a mais / 1 a menos | 0 / 17 | 0 / 16 | passou |
| 5. preferência do juiz | não perde | 18 | **12** (38 empates) | **reprovou** |
| 6. resumos com até três frases | 1 a menos | 20 | 20 | passou |

A causa está no acionamento. Com "Faz um resumo curto" e "Explica em linguagem simples", a Skill nova foi acionada em 2 de 30 textos e a antiga em nenhum: ali as duas versões eram o modelo sozinho, e a diferença de erros (8 contra 4) é acaso. No desenvolvimento cada pedido tinha uma redação só, e era outra. Nos e-mails, em que as duas foram acionadas, a nova rodou mais o `compare` (17 contra 13) e o único erro real foi da antiga.

## Segunda e última tentativa

**O que muda:** a descrição da Skill, que é o que o agente lê para decidir se a usa. Ela passa a dizer "sempre que o usuário entregar um texto e pedir outro a partir dele", com resumo, explicação e e-mail logo no começo, "mesmo em pedido curto". O parágrafo de "O essencial" é o da primeira tentativa, sem mudança.

No desenvolvimento, com 36 textos novos e oito formas de pedir, a Skill foi acionada em 34 (16 com a antiga) e o `compare` rodou em 28 (8 com a antiga). Com a folha classificada sem ver a versão: 2 textos com erro real, contra 3 com a Skill antiga e 5 sem Skill nenhuma. O braço sem Skill veio de um engano meu: uma versão da descrição tinha um dois-pontos que quebrava o cabeçalho, e a Skill não carregou.

**Custo, já conhecido:** conferir leva tempo. O resumo passou de 11 para 53 segundos por sessão, e o e-mail, de 29 para 49.

### Conferência

Vinte e quatro textos para cada um dos três pedidos (e-mail, resumo, leigo) e 6 para cada um dos outros três, todos da metade reservada e fora da primeira conferência. **Os três primeiros são pedidos com oito redações que ainda não foram usadas** (`PHRASES["conf2"]` em `scripts/experiments/v042_skill_real_text.py`). O resto é igual: duas versões, uma sessão por texto, folha embaralhada, rótulos antes da contagem.

### Critérios

1. E-mail, resumo e leigo (72): Skill acionada em **65 ou mais**, `compare` em **36 ou mais**. É a mesma proporção de antes, agora com o leigo.
2. E-mails com frase sem lastro: **não mais** que com a antiga. Mudou: a primeira conferência mostrou que a Skill antiga quase não erra aí (1 de 20), então esta versão **não vai dizer** que melhora isso.
3. Textos com erro real em e-mail, resumo e leigo, somados: **não mais** que com a antiga (igual).
4. Corrigir, clarear e melhorar (18): no máximo **um a mais** com erro real, `compare` em no máximo **uma sessão a menos** (igual).
5. Preferência do juiz, somados os 90: a nova **não perde** (igual).
6. Pedidos de "até quatro linhas" ou "um parágrafo": a média de palavras dos resumos é no máximo **20% maior** que com a antiga.

Se reprovar, a mudança da Skill sai.

### Sorteio da segunda, registrado antes da primeira sessão

Os primeiros de cada sorteio, sem troca, menos nos textos para clarear: entraram os seis primeiros que estavam inteiros em português, em dois sorteios.

mail: `n6-0115`, `mq-0059`, `nf-0040`, `n5-0094`, `n6-0044`, `n8-0048`, `n15-0021`, `n12-0101`, `nt-0119`, `n13-0116`, `mq-0009`, `fb-0045`, `n17-0099`, `nt-0098`, `fb-0013`, `news-0110`, `n11-0009`, `n7-0091`, `n5-0039`, `n6-0055`, `n13-0051`, `n10-0071`, `n16-0049`, `news-0084`; short: `nt-0005`, `n5-0046`, `nf-0111`, `n6-0004`, `nt-0103`, `news-0058`, `mq-0043`, `n11-0071`, `n7-0113`, `n5-0077`, `n4-0057`, `nt-0022`, `nt-0043`, `n16-0036`, `n11-0010`, `n17-0066`, `n13-0025`, `xp-0009`, `n12-0098`, `lq-0015`, `n14-0091`, `n15-0037`, `n8-0120`, `n8-0077`; lay: `sci-0014`, `s9-0073`, `s16-0028`, `s14-0009`, `sf-0111`, `s7-0053`, `sci-0010`, `sf-0061`, `s10-0030`, `s12-0108`, `s10-0029`, `s6-0092`, `s10-0041`, `s10-0120`, `sg-0071`, `s4-0032`, `s8-0051`, `sf-0032`, `sg-0061`, `s14-0032`, `s12-0042`, `s7-0067`, `cz-0008`, `s5-0120`; clear: `xi-0097`, `xg-0050`, `xh-0073`, `xi-0006`, `xh-0022`, `xh-0028`; fix: `news-0107`, `mq-0018`, `n17-0047`, `n15-0093`, `n4-0107`, `nt-0117`; prose: `sg-0027`, `s7-0057`, `s4-0106`, `s6-0113`, `s12-0069`, `sf-0081`.

### Resultado da segunda tentativa: passou nos seis critérios

| Critério | Limite | Skill antiga | Skill nova (`82e86ca`) | |
|---|---|---|---|---|
| 1. acionada / `compare`, em 72 | 65 / 36 | 41 / 26 | **72 / 59** | passou |
| 2. e-mails com frase sem lastro | não mais | 3 | **1** | passou |
| 3. textos com erro real (e-mail, resumo, leigo) | não mais | 14 | **2** | passou |
| 4. corrigir, clarear, melhorar: erro real / `compare` | 1 a mais / 1 a menos | 0 / 17 | 1 / 17 | passou, no limite |
| 5. preferência do juiz (33 empates) | não perde | 28 | **29** | passou |
| 6. palavras nos resumos de parágrafo ou quatro linhas | 20% a mais (127) | 106 | 123 | passou |

Dos 32 trechos da folha, classifiquei 19 como erro real antes de abrir a chave: 16 eram da antiga e 3 da nova.

A preferência não é igual em tudo. A nova ganha em leigo (14 a 8) e resumo (7 a 3), e **perde em e-mail (5 a 9) e em corrigir (0 a 4)**. Li os casos: no e-mail "curto" a nova guarda mais coisa do original (180 palavras contra 158); em corrigir, as duas acertam quase o mesmo, mas a nova deixou passar mais vírgulas e, num texto, passou para o encontro um elogio que era da universidade.

## Desvio da política de textos

No primeiro diagnóstico, enviei ao provedor do modelo seis avaliações de loja (corpus B2W, 12 sessões) e três discursos da Câmara sem consultar antes a política de cada corpus. As avaliações exigem permissão para isso, e a dos discursos é desconhecida. Nenhum desses textos entrou no repositório nem na conferência. O sorteio agora só aceita item registrado como CC BY ou domínio público, das fontes permitidas.

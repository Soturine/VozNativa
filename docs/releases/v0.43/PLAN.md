# Plano da v0.43: comando que roda de primeira e texto curto de verdade

Aberta em 26/12/2026, logo depois da v0.42, por ordem permanente do mantenedor. Alvo: o que as sessões reais da v0.42 mostraram de errado.

## O que se viu antes de mudar

**1. O host barra metade das sessões.** Em 275 sessões reais em que a Skill foi usada, 143 tiveram um comando dela recusado. A causa é a nossa instrução: ela mandava "agir pelo código de saída", e o agente acrescentava `; echo "EXIT=$?"` ou cortava a saída com `| head`. O host não libera comando composto. Numa sessão ao vivo com uma pessoa, isso vira pedido de autorização; na nossa medição, uma volta perdida. O código não faz falta: o `status` está no começo do JSON.

**2. "Curto" sai longo.** Em pedidos de e-mail curto, recado ou mensagem rápida, a Skill da `0.42.0rc1` escreveu em média 135 palavras, com casos acima de 200.

**3. "Corrija os erros" não é defeito.** A v0.42 deixou essa dúvida na fila, porque o juiz preferia a Skill antiga. Medido agora com 64 erros plantados em 16 textos reais:

| | modelo sozinho | Skill 0.42 |
|---|---|---|
| erros corrigidos | 64 | 61 |
| outros trechos mexidos | 43 | 14 |

Os três que ficaram estavam dentro de citações, e a Skill avisou a pessoa. O juiz preferia quem mexia mais.

## O que muda

Só o `SKILL.md`:

- **"Rode cada comando sozinho":** a linha começa em `python` e termina no último argumento. A tabela de resultado passa a ser lida pelo `status`.
- **"Pediram curto, breve ou rápido?":** no máximo três frases, sem contar saudação e assinatura. Tamanho dito pela pessoa vale mais.

No desenvolvimento, em 16 pedidos curtos, um limite de 80 palavras não segurou (média de 111, com caso de 169). O de três frases deu 91. Comando barrado: nenhum em 84 sessões com a instrução nova.

## Conferência

Textos da metade reservada que não entraram em conferência anterior, sorteados depois deste commit; as duas versões rodam ao mesmo tempo, uma sessão por texto:

- **A.** 24 pedidos curtos, com quatro redações não usadas (`PHRASES["conf3"]`);
- **B.** 16 textos com quatro erros plantados em cada, com quatro redações não usadas (`scripts/experiments/v043_skill_proofread.py`);
- **C.** 16 pedidos comuns, 8 resumos e 8 explicações para leigo, com as redações da conferência da v0.42.

**Sorteio, registrado antes da primeira sessão:** os primeiros de cada lista, sem troca. A: `n17-0085`, `nf-0052`, `n10-0108`, `mr-0008`, `n9-0046`, `n14-0009`, `n6-0091`, `news-0106`, `n9-0031`, `xp-0066`, `xp-0013`, `n8-0022`, `n7-0035`, `n7-0118`, `n8-0051`, `n5-0098`, `n16-0025`, `n12-0005`, `n14-0106`, `mr-0037`, `n12-0088`, `n5-0055`, `n9-0097`, `mr-0056`. B: `n17-0068`, `news-0020`, `n10-0001`, `n10-0069`, `n11-0011`, `news-0003`, `n7-0096`, `fb-0030`, `n12-0042`, `n8-0060`, `n5-0054`, `n6-0001`, `n13-0053`, `n7-0094`, `n9-0037`, `n13-0057`. C: `n8-0023`, `n14-0113`, `n6-0047`, `nt-0070`, `n9-0092`, `xn-0013`, `n6-0023`, `n13-0021`, `s16-0094`, `sg-0048`, `s13-0043`, `s6-0101`, `sci-0088`, `s12-0095`, `s4-0058`, `sci-0030`.

### Critérios

1. Sessões com comando barrado: **no máximo 3 de 56** com a Skill nova. Se a antiga tiver menos de 12, não há o que provar, e reprova.
2. Sessões com `compare`: no máximo **uma a menos** que com a antiga.
3. Em A, média de palavras: **no máximo 80%** da antiga, e no máximo **2 textos** acima de 150 palavras.
4. Em A, preferência do juiz: a nova **não perde**.
5. Em A e C, textos com erro real, lidos às cegas como na v0.42: no máximo **2 a mais**. A folga existe porque as duas versões erram pouco e um ou dois casos são acaso; esta versão não diz que melhora isso.
6. Em B, erros corrigidos: no máximo **2 a menos** de 64; outros trechos mexidos: no máximo **4 a mais**.

Se um critério falhar, a mudança que falhou sai ou tem uma segunda tentativa, com textos novos.

## Primeira tentativa: reprovada no critério 6

| critério | 0.42 | nova | limite | |
|---|---|---|---|---|
| 1. sessões com comando barrado (56) | 32 | 0 | ≤ 3 | passou |
| 2. sessões com `compare` | 47 | 52 | ≥ 46 | passou |
| 3. média de palavras em A | 132,5 | 93,5 (71%) | ≤ 80% | passou |
| 3. textos acima de 150 palavras | 7 | 2 | ≤ 2 | passou |
| 4. preferência do juiz em A | 1 | 11 (12 empates) | não perde | passou |
| 5. textos com erro real em A e C | 1 | 1 | ≤ 2 a mais | passou |
| 6. erros corrigidos em B (64) | 63 | 62 | ≤ 2 a menos | passou |
| 6. outros trechos mexidos em B | 51 | 68 | ≤ 4 a mais | **reprovou** |

As duas versões trocam palavra certa por outra quando o pedido é só corrigir ("tormentas" por "tempestades", "solicita" por "pede"). Um texto mal traduzido concentrou quase metade das trocas.

## Segunda e última tentativa

A Skill ganha uma regra para pedido de correção: **"Sem erro, sem troca"**. Cada mudança conserta uma regra que o original quebra; o que é gosto vai na resposta, não no arquivo. No desenvolvimento, em 32 textos com 128 erros plantados (16 deles os da conferência reprovada, que viraram desenvolvimento), os outros trechos mexidos caíram de 82 para 47. Ficaram 6 erros, contra 5, todos dentro de falas citadas. A primeira redação da regra deixou três sessões sem `compare`; a final manda rodá-lo sempre.

Conferência com textos novos, sorteados depois deste commit, com redações novas em A e B (`conf4`): A 24, B **24** (96 erros), C 16; 64 textos. Os critérios são os mesmos, com os mesmos limites absolutos: no critério 1, no máximo 3 de 64; no 6, no máximo 2 corrigidos a menos de 96 e no máximo 4 trechos a mais. O 6 fica mais severo, porque há mais textos para a mesma folga. Se reprovar, a mudança que falhou sai.

**Sorteio da segunda, registrado antes da primeira sessão:** A: `n10-0092`, `n5-0069`, `n7-0102`, `n14-0048`, `n17-0105`, `n9-0105`, `n11-0030`, `nt-0081`, `news-0095`, `n16-0114`, `n11-0099`, `n15-0049`, `nt-0032`, `n16-0030`, `lq-0008`, `n17-0048`, `xp-0014`, `nt-0013`, `n16-0088`, `nf-0017`, `lq-0011`, `nf-0042`, `cn-0009`, `n11-0083`. B: `nf-0120`, `xp-0032`, `n5-0042`, `n7-0115`, `n13-0062`, `n5-0023`, `news-0076`, `n17-0046`, `n10-0028`, `xp-0012`, `xn-0003`, `fb-0026`, `n12-0024`, `news-0069`, `n12-0050`, `n16-0094`, `n11-0043`, `mr-0031`, `n17-0005`, `n4-0051`, `n15-0102`, `fb-0057`, `n15-0043`, `mq-0010`. C: `n15-0034`, `n12-0023`, `n8-0052`, `n5-0065`, `n9-0011`, `n9-0107`, `n12-0058`, `n14-0042`, `s4-0017`, `sg-0114`, `s11-0029`, `s6-0100`, `s8-0030`, `s13-0048`, `s5-0044`, `s5-0095`.

### Resultado da segunda tentativa: passou nos seis critérios

| critério | 0.42 | nova (`bf73c81`) | limite | |
|---|---|---|---|---|
| 1. sessões com comando barrado (64) | 30 | **0** | ≤ 3 | passou |
| 2. sessões com `compare` | 55 | **59** | ≥ 54 | passou |
| 3. média de palavras em A | 133,9 | **84,9** (63%) | ≤ 80% | passou |
| 3. textos acima de 150 palavras | 6 | **0** | ≤ 2 | passou |
| 4. preferência do juiz em A (12 empates) | 0 | **12** | não perde | passou |
| 5. textos com erro real em A e C | 1 | 1 | ≤ 2 a mais | passou |
| 6. erros corrigidos em B (96) | 92 | 92 | ≤ 2 a menos | passou |
| 6. outros trechos mexidos em B | 37 | 33 | ≤ 4 a mais | passou |

Os quatro erros que ficaram são os mesmos nas duas versões. Todos estão em falas citadas, e a Skill avisou a pessoa. Dos 18 trechos da folha, classifiquei 2 como erro real antes de abrir a chave, um de cada versão.

A diferença em "outros trechos" é pequena: 33 contra 37. A regra "Sem erro, sem troca" evitou a piora que reprovou a primeira tentativa, mas esta conferência **não** prova que ela melhora a 0.42.

O que isso não prova: um modelo só, um host só (Claude Code). Outro host pode ter outra regra de permissão.

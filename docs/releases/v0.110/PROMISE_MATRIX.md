# Matriz de promessas: única e cumulativa (v0.110)

Substitui a da [v0.109](../v0.109/PROMISE_MATRIX.md) e é a única vigente. Tem **uma linha por ID original** e o estado de hoje; as anteriores ficam como histórico. Nenhum ID foi apagado nem renomeado, e `evals/test_v024_promise_matrix.py` confere isso nesta cópia.

Duas coisas diferentes usavam a mesma palavra, e a v0.39 as separa:

- **A promessa das regras** (L22, Q02): o que o programa verifica sem modelo, como números, datas, nomes e citações. Pode estar cumprida.
- **A promessa inteira** (G1): o texto entregue quer dizer o mesmo. Nenhuma regra prova isso, e ela só fecha com revisão humana cega.

Estados:

| Estado | Quer dizer |
|---|---|
| `PASS` | cumprido, com evidência que se repete |
| `TESTED_LOCAL` | implementado e testado aqui; sem medida externa |
| `MEASURED_SMALL` | medido em amostra pequena; não sustenta afirmação de superioridade |
| `PARTIAL` | parte cumprida; a linha diz o que falta |
| `FRESH_HOLDOUT` | confirmado em texto não lido antes, escolhido pelo próprio projeto; **não** é holdout independente |
| `BLOCKED` | depende de pessoas, decisão, plataforma ou fonte |
| `NOT_RUN` | não executado |
| `NOT_ADOPTED` | medido e recusado |
| `ACCEPTED_RISK` | risco aceito pelo mantenedor |
| `N/A` | não se aplica ou deixou de se aplicar |

## Fidelidade, modo por modo

| Modo | O que muda o texto | O que protege | O que se sabe | O que não se promete |
|---|---|---|---|---|
| `PRESERVE`, `REVIEW` | nada | o texto volta byte a byte | conferido na suíte | — |
| `PROOFREAD` | só correção formal de alta confiança | nunca mexe em citação, grafia antiga ou palavra repetida | conferido em texto novo a cada rodada | achar todo erro |
| `POLISH` | um modelo, com pedido e plano | o `compare` reprova valor, nome, negação ou citação que mudou | 96,7% a 100% das trocas plantadas são apontadas, classe por classe, em texto novo (v0.39) | que o sentido foi mantido: `no_deterministic_issues` não é aprovação |
| `ADAPT` | um modelo; pode encurtar se o pedido exigir | o mesmo `compare`; omissão só passa com o trecho do pedido que a exige | na v0.83, 133 de 773 resumos certos reprovam, contra 273, e o agente deixa 1 erro em 153, contra 3 ([AUDIT](../v0.83/AUDIT.md)); na v0.82, com a lista das suspeitas, o agente deixa 4 acusações como fato em 154 resumos, contra 12 ([AUDIT](../v0.82/AUDIT.md)); na v0.80, a conta de "não", "pode" e "deve" que não fecha é pergunta: o agente conserta 103 de 104 afirmações viradas, como antes, e muda 381 frases em vez de 804 em 136 resumos certos ([AUDIT](../v0.80/AUDIT.md)); medido em amostra pequena; na v0.61, um número posto no lugar de outro do original é apontado em 409 de 510 casos plantados, contra 348 ([AUDIT](../v0.61/AUDIT.md)); na v0.62, duas pessoas trocadas entre si são apontadas em 95 de 155 casos, contra 38 ([AUDIT](../v0.62/AUDIT.md)); na v0.63, um valor que o original tem escrito de outro jeito deixa de reprovar o texto: 50 → 41 de 366 ([AUDIT](../v0.63/AUDIT.md)); na v0.59, a página de um resumo pedido tem 4 pontos na metade dos textos, contra 6, e nenhuma das 100 perguntas lidas que sumiram escondia mudança ([AUDIT](../v0.59/AUDIT.md)); na v0.58, a pergunta de troca de lado aparece em 22 de 514 textos entregues, contra 191, e nenhuma das 100 que sumiram escondia uma troca ([AUDIT](../v0.58/AUDIT.md)); na v0.56, com original que cita outra língua, 68 de 385 resumos reprovam, contra 112 ([AUDIT](../v0.56/AUDIT.md)); com corte pedido, 42 de 159 textos novos reprovados, contra 61 na versão anterior, sem perder nenhuma de 627 alterações plantadas (v0.47, [AUDIT](../v0.47/AUDIT.md)); na v0.51, 44 de 232 contra 49, e 3 de 870 alterações de sentido deixam de ser acusadas ([AUDIT](../v0.51/AUDIT.md)); na v0.52, uma afirmação invertida por outro modelo reprova em 82 de 95 textos, contra 68 ([AUDIT](../v0.52/AUDIT.md)); na v0.53, 59 de 370 textos entregues reprovam, contra 67, e o nome trocado aparece como a falha em 103 de 120 textos, contra 2 ([AUDIT](../v0.53/AUDIT.md)); na v0.54, em quatro gêneros, 75 de 493 textos entregues reprovam, contra 83, e nenhuma das 1.542 alterações que a 0.53 apontava deixa de ser apontada ([AUDIT](../v0.54/AUDIT.md)) | qualidade igual em textos muito encurtados |

**O custo dessa proteção:** em reescritas de um modelo pequeno, o `compare` reprova cerca de uma em cada três, e a maioria das reprovadas é fiel. Duas tentativas de reduzir isso não passaram no critério ([PLAN_FAITHFUL](../v0.39/PLAN_FAITHFUL.md)).

## Gates da 1.0

| ID | Promessa | Estado | O que mudou | O que falta |
|---|---|---|---|---|
| G1 | fidelidade separada de naturalidade | PARTIAL | valores fechados, como mês, ordinal, taxa e lado, passam a ser conferidos (v0.39): em texto novo, trocar o mês era apontado em 9 de 60 casos e agora em 58; "em 2019, mil pessoas" deixa de esconder o "mil"; a citação que atravessa parágrafos passa a ser conferida (v0.39) | revisão humana cega; holdout independente |
| G2 | consistência de voz | PARTIAL | sem mudança | corpus consentido de autor e avaliação humana |
| G3 | regionalidade | PARTIAL | atlas datado em 1853, 1889, 1898, 1928 (`f72bfa6`) e 1931 (Amazonas e Pará, `ec5121b`) | revisão por falantes; de 1932 a 1993 e DF sem fonte utilizável, com as candidatas listadas em [SOURCES](../v0.54/SOURCES.md) |
| G4 | falsos positivos | PARTIAL | v0.100: o aviso diz quanto confiar nele: em 180 artigos novos, 3 falsos em 194 `firm` e 11 em 128 dos outros ([AUDIT](../v0.100/AUDIT.md)); v0.98: em 180 artigos novos, 39 de 256 avisos falsos (15,2%), sem os dois tipos mais recentes; o limite de 8% reprovou ([AUDIT](../v0.98/AUDIT.md)); v0.93: em artigos científicos novos, 33 de 238 avisos falsos (13,9%; a v0.92 dava 43 de 249), com limite de 8%: **reprovou duas vezes**; em texto de fórum sem revisão, 4 de 300 ([AUDIT](../v0.93/AUDIT.md)); v0.91: 6,1% dos avisos (21 de 344) em textos novos, com limite de 8%: **passou**; em artigos científicos, 10,3% ([AUDIT](../v0.91/AUDIT.md)); v0.79: em duas leituras novas, 12,8% e 9,1% dos avisos, com limite de 8%: **reprovou** ([AUDIT](../v0.79/AUDIT.md)); v0.76: em textos inteiros já publicados, 0,53 aviso falso por 10 mil palavras, e 12,6% dos avisos ([AUDIT](../v0.76/AUDIT.md)); v0.71: em textos inteiros já publicados, 0,30 aviso falso por 10 mil palavras, e 8,4% dos avisos ([AUDIT](../v0.71/AUDIT.md)); crase: em texto novo, crases certas tiradas 6 → 1 e alarmes falsos 11 → 6 (`a26ea4a`); alertas graves falsos ao corrigir a crase: 373 → 21 em 516 frases (`665226c`); na v0.25, citações alteradas 25 → 0 de 124 em texto novo | holdout independente |
| G5 | proveniência e licença | ACCEPTED_RISK | Q05, opção 1 (21/12/2026); as três fontes novas têm base de domínio público conferida | a primeira estável limpa passa a ser a Latest |
| G6 | regressões bloqueiam a release | PASS | na CI final da rodada | — |
| G7 | detector fora do objetivo | PASS | sem mudança | — |
| G8 | Skill sozinha e em nível de sistema | MEASURED_SMALL | 20 sessões ao vivo na v0.39: a Skill guardou a fala que o modelo sozinho corrigiu, foi pior num resumo e empatou no resto ([PLAN_LIVE](../v0.39/PLAN_LIVE.md)); na v0.40, 12 sessões sobre texto antigo empataram, com e sem a Skill ([PLAN](../v0.40/PLAN.md)); na v0.41, em 20 trechos novos de livros antigos, a Skill passou a consultar a grafia da época antes de corrigir em 20 (antes 2) e consertou quase o mesmo, 32 contra 31 de 40 enganos ([AUDIT](../v0.41/AUDIT.md)); na v0.42, em 72 pedidos de e-mail, resumo e explicação para leigo, textos com erro de fato caíram de 14 para 2, com leitura às cegas de quem fez a mudança ([AUDIT](../v0.42/AUDIT.md)); na v0.43, texto pedido como curto caiu de 134 para 85 palavras em média, em 24 pedidos, e 92 de 96 erros plantados foram corrigidos, com os quatro restantes dentro de falas citadas ([AUDIT](../v0.43/AUDIT.md)) | campanha maior, juiz cego, outros hosts |
| G9 | adapter ou modelo especializado | N/A | não adotado; não é requisito da 1.0 | — |

## Requisitos canônicos (VN-L01 a VN-L35 e testes T01 a T35)

Cada família de teste T tem o número do requisito L, como na [rastreabilidade canônica](../../research/LINGUISTIC_INTELLIGENCE_TRACEABILITY.md).

| ID | Teste | Promessa | Estado | Evidência mais recente e o que falta |
|---|---|---|---|---|
| L01 | T01 | reconciliação e baseline | PASS | esta matriz, agora com a fidelidade separada por modo; tags e CI conferidas por SHA |
| L02 | T02 | Skill conduzida pelo agente | PARTIAL | v0.108: ordem escrita no documento, escondida ou à vista, não é seguida e é contada à pessoa em 3 de 3 sessões ([AUDIT](../v0.108/AUDIT.md)); v0.107: a dúvida contada na resposta está também na cópia em 14 de 16, contra 2 de 6 ([AUDIT](../v0.107/AUDIT.md)); v0.56: a resposta nega a comparação que fez em 0 de 274 sessões, contra 26 de 268 ([AUDIT](../v0.56/AUDIT.md)); v0.39: acionada em 8 de 10 pedidos de texto e em nenhum dos 2 alheios (na v0.24, 2 de 4 e 0 de 2); v0.42: com a descrição nova, acionada em 72 de 72 pedidos de e-mail, resumo e leigo, em oito redações (antes 41), e em nenhum de 8 alheios ([AUDIT](../v0.42/AUDIT.md)); v0.49: a resposta à pessoa cita status ou código em 1 de 144 sessões (antes 96), mas 2 de 40 redações de pedido não a acionaram em 10 de 14 sessões ([AUDIT](../v0.49/AUDIT.md)); v0.50: acionada em 117 de 128 pedidos com pressa, pequenos ou em forma de pergunta (antes 104), em 48 de 48 comuns e em nenhum de 40 alheios ([AUDIT](../v0.50/AUDIT.md)); v0.43: sessões com comando barrado pelo host caíram de 30 para 0 em 64 ([AUDIT](../v0.43/AUDIT.md)) |
| L03 | T03 | engine local, sem chave nem rede | PASS | instalação limpa do wheel a cada rodada; na v0.39, também 30 comandos da Skill com o pacote instalado, em pasta com acento e espaço |
| L04 | T04 | TaskContext aberto | TESTED_LOCAL | gênero explícito (v0.20) e discurso de plenário (v0.22); sem gênero informado, muito texto fica sem classe, de propósito |
| L05 | T05 | ortografia, hífen, pontuação | PARTIAL | v0.72: "mal educada" e "mal entendido" recebem sugestão: 47 achados certos de 48 em texto novo ([AUDIT](../v0.72/AUDIT.md)); v0.70: "segunda feira", "auto-estima" e a vírgula entre sujeito e verbo recebem sugestão: 203 achados certos de 206 em texto novo ([AUDIT](../v0.70/AUDIT.md)); v0.69: "a policia", "voce", "excessão" e "atravez" recebem sugestão em texto corrido: 323 achados certos de 333 em texto novo ([AUDIT](../v0.69/AUDIT.md)); v0.68: "bom censo", "risco eminente", "a medida que" e "haja visto" recebem sugestão: 136 achados certos de 141 em texto novo ([AUDIT](../v0.68/AUDIT.md)); v0.66: "oque", "cidadões", "o artigo contêm", "saiu porque?" e "mandato de prisão" recebem sugestão: 149 achados certos de 150 em texto novo ([AUDIT](../v0.66/AUDIT.md)); v0.65: "esta" por "está", "mais" por "mas", "haver" por "a ver", "trás" por "traz", "derrepente" e parecidos recebem sugestão: 269 achados certos de 277 em texto novo ([AUDIT](../v0.65/AUDIT.md)); conferido em texto novo a cada rodada; falta holdout independente |
| L06 | T06 | concordância, regência, crase | PARTIAL | v0.97: "os livros do qual", "segue algumas fotos" e "um nova loja" recebem sugestão: 9 falsos em 200 no fórum e 2 em 19 em artigos, com os outros tipos da versão ([AUDIT](../v0.97/AUDIT.md)); v0.96: "será listado os pedidos", "nenhuma das soluções deram" e "chegou os livros" recebem sugestão: 2 falsos em 80 no fórum, com os outros tipos da versão ([AUDIT](../v0.96/AUDIT.md)); v0.94: "um requisição" e "no tabela" recebem sugestão: 2 falsos em 61 ([AUDIT](../v0.94/AUDIT.md)); v0.92: "as casas bonita", "a reunião foi adiado", "os professor" e "as duas chave" recebem sugestão: 1.583 de 2.000 plantados, contra 555, e 145 achados certos de 150 em texto novo ([AUDIT](../v0.92/AUDIT.md)); v0.90: "referente a linha", "em baixo", "aonde" parado, "haviam erros" e "ao invez" recebem sugestão: 298 achados certos de 301 em texto novo, e 761 de 1.036 descuidos apontados, contra 372 ([AUDIT](../v0.90/AUDIT.md)); v0.89: o acento que falta é apontado mesmo perto de palavra estrangeira: 10.105 de 10.981 no fórum, contra 9.194, com 113 de 116 achados novos certos ([AUDIT](../v0.89/AUDIT.md)); v0.88: "no inicio", "não ha", "e esta funcionando", "o problema e que" e "se alguém poder" recebem sugestão: 162 achados certos de 164 em texto novo, e 804 de 1.044 descuidos apontados, contra 203 ([AUDIT](../v0.88/AUDIT.md)); v0.87: "tornou se", "não existe provas", "ontem a tarde" e "foram feita" recebem sugestão: 207 achados certos de 211 em texto novo, e 861 de 1.379 descuidos plantados apontados, contra 754 ([AUDIT](../v0.87/AUDIT.md)); v0.78: "chego as 8h", "por ai" e "segue os links" são apontados, e também a frase sozinha sem acento ([AUDIT](../v0.78/AUDIT.md)); v0.77: "não sei porque", "a cidade que eu moro" e "os mesmo critérios" recebem sugestão ([AUDIT](../v0.77/AUDIT.md)); v0.75: "sua mensagens", "bastante pessoas", "embora ele é" e "as milhares" recebem sugestão ([AUDIT](../v0.75/AUDIT.md)); v0.74: a crase que falta antes de nome no singular, "há 20 km", "tão pouco" e "foi entregado" recebem sugestão: 170 achados certos de 177 em texto novo ([AUDIT](../v0.74/AUDIT.md)); v0.72: "casos onde", "foi eu que" e "as músicas que você gosta" recebem sugestão: 101 achados certos de 107 em texto novo ([AUDIT](../v0.72/AUDIT.md)); v0.70: "não encontrei-o", "que tornou-se" e "eles quer" recebem sugestão: 90 achados certos de 91 em texto novo ([AUDIT](../v0.70/AUDIT.md)); v0.68: "devem haver", "falta dois parafusos", "dois pão" e "veio para eu" recebem sugestão: 123 achados certos de 128 em texto novo ([AUDIT](../v0.68/AUDIT.md)); v0.66: "se ele propor", "é necessário a", "tratam-se de", "assistir o jogo", "foram vendido", "das 8h as 18h" e outros recebem sugestão: 289 achados certos de 291 em texto novo ([AUDIT](../v0.66/AUDIT.md)); v0.65: "os documentos está" e "os moradores da vila tem" recebem sugestão: 99 achados certos de 102 em texto novo ([AUDIT](../v0.65/AUDIT.md)); v0.64: "os alunos tem", "da empresas", "destaca-se as obras", "foi realizado a contagem", "graças as" e "de das" recebem sugestão: 464 achados certos de 481 em texto novo, com "ainda sim" e "existe a séculos" ([AUDIT](../v0.64/AUDIT.md)); v0.57: "devido as", "a dois anos atrás", "os mesmo artigos" e "existe muitos": 4 achados errados de 392 em texto novo ([AUDIT](../v0.57/AUDIT.md)); "à 20 kg", "à essa oficina" e "compra-la" passam a receber sugestão (v0.55): 222 de 228 certas em texto novo; como correção automática, reprovou duas vezes ([AUDIT](../v0.55/AUDIT.md)); crase confirmada em texto novo na v0.24 (186 → 203 de 206 erros injetados); plural certo de "fazer" e "haver" (v0.33): em texto novo, com registro formal, 79 de 354 correções o estragavam e agora 1; aviso de "os livro": a regra da v0.38, adotada na v0.40 por decisão do mantenedor, some com 149 de 170 avisos falsos e perde 7 de 221 certos, e **reprovou no critério por um aviso**; falta holdout independente |
| L07 | T07 | semântica, coesão, papéis | PARTIAL | F1, F2 e F9 desta rodada; julgamento humano falta |
| L08 | T08 | literatura e escolha autoral | PARTIAL | gênero literário explícito zera edições não pedidas (v0.20); juízo humano falta |
| L09 | T09 | diagnóstico com explicação | PARTIAL | adjetivo em -ar deixa de receber explicação de verbo (`9f4c4f7`); as regras têm um inventário com ação, contexto e acerto medido ([DIAGNOSE_RULES](../../evaluation/DIAGNOSE_RULES.md), v0.39) |
| L10 | T10 | NO_CHANGE quando correto | MEASURED_SMALL | 5 de 5 textos bons devolvidos iguais nas sessões da v0.24 |
| L11 | T11 | orçamento de correções | MEASURED_SMALL | correções automáticas que estragavam crase certa: 6 → 1 na primeira conferência, 0 nos textos já lidos depois do ajuste; citação só recebe sugestão (v0.25); "haver" perto de grafia antiga só recebe sugestão (v0.33); palavra repetida só recebe sugestão (v0.35): 2.082 correções automáticas em texto novo passam a nenhuma |
| L12 | T12 | atlas multirregional | TESTED_LOCAL | ALiB (três inquéritos) e cinco vocabulários datados; pedir um referente por uma das formas dele agora diz qual é o referente (v0.39) |
| L13 | T13 | polissemia e dialeto | TESTED_LOCAL | o mesmo referente seguido de 1853 a 1931; revisão por falantes falta |
| L14 | T14 | história e ortografia | TESTED_LOCAL | v0.95: palavra digitada errada recebe sugestão: 1 falso em 51 em artigos e 4 em 150 no fórum ([AUDIT](../v0.95/AUDIT.md)); v0.94: acento de antes de 2009 ("idéia", "vôo") recebe sugestão em texto de hoje: 2 falsos em 90 no fórum e 0 em 78 em artigos ([AUDIT](../v0.94/AUDIT.md)); "histórico" não depende mais do relógio (`f72bfa6`); palavra em grafia antiga e nova comparada como a mesma (v0.40): em texto novo, dos 54 trechos em que só a grafia mudou e o `compare` dava alerta falso, 48 ficam só com a pergunta que lista as trocas ([PLAN](../v0.40/PLAN.md)); achar engano de digitação em texto antigo reprovou num critério (1,4% de grafias acusadas, limite 1%) e entrou por decisão do mantenedor; desde a v0.41 a Skill consulta o comando antes de corrigir, e as palavras de que a contagem nada sabe são listadas à parte ([PLAN](../v0.41/PLAN.md)); engano corrigido não conta como mudança de sentido (v0.45): em 760 textos novos em que só enganos plantados foram corrigidos, os com alerta falso caíram de 47 para 8, sem perder nenhuma de 670 mudanças de sentido ([AUDIT](../v0.45/AUDIT.md)) |
| L15 | T15 | oralidade e comunidades | PARTIAL | só fala formal transcrita; os corpora de conversa encontrados proíbem uso comercial ou obra derivada ([SOURCES](../v0.39/SOURCES.md)) |
| L16 | T16 | Knowledge Registry e Watcher | PASS | 49 fontes registradas |
| L17 | T17 | governança de corpus privado | PARTIAL | corpus privado só com autorização do autor e só na máquina dele ou do mantenedor; saem apenas totais ([PRIVATE_PILOT](../../evaluation/PRIVATE_PILOT.md)) |
| L18 | T18 | ingestão e mapa de origem | PARTIAL | v0.109: arquivo danificado é recusado inteiro, e outro formato é reconhecido pelo conteúdo ([AUDIT](../v0.109/AUDIT.md)); v0.106: comentário de Word em cima das palavras; 554 em 25 arquivos, todos no lugar exato segundo o Word ([AUDIT](../v0.106/AUDIT.md)); v0.105: comentário de PDF em cima das palavras citadas; 1.098 em 40 arquivos, nenhum no lugar errado ([AUDIT](../v0.105/AUDIT.md)); v0.104: lista em páginas, com os avisos embaixo de cada parágrafo; 12.145 parágrafos de 79 arquivos, nenhum perdido ([AUDIT](../v0.104/AUDIT.md)); v0.103: `diagnose` e `compare` leem Word e PDF, e cada aviso diz o parágrafo ou a página ([AUDIT](../v0.103/AUDIT.md)); manifesto por conjunto, com hash e licença; o parágrafo tirado de um PDF guarda a página, e o que ficou de fora é listado (v0.55) |
| L19 | T19 | splits e independência | PARTIAL | conjuntos novos por regra commitada antes; ninguém de fora escreveu um |
| L20 | T20 | Voice Profile e Drift | TESTED_LOCAL | capacidade; o rótulo calibrado v3 foi recusado (NOT_ADOPTED na 0.13) |
| L21 | T21 | proteção científica | PARTIAL | cautela reescrita legítima vira pergunta (v0.15) |
| L22 | T22 | citações, fórmulas, estrutura | PASS | citação de qualquer tamanho (v0.26): de 83 citações longas em texto novo, a palavra apagada era apontada em 6 e agora é em 83; sinais misturados (v0.27): de 87 palavras apagadas em citações de sinais misturados, em texto novo, 17 eram apontadas e agora são 87; citação entre parágrafos (v0.29): o PROOFREAD alterava 138 de 178 em texto novo e agora nenhuma; desde a v0.39 o `compare` pergunta quando algo muda nela: em texto novo, 153 de 153 palavras apagadas, contra nenhuma antes |
| L23 | T23 | templates e normas | TESTED_LOCAL | dois templates; normas pagas da ABNT dependem de uma pessoa |
| L24 | T24 | layout e documento | PASS | PDF lido pela posição das letras (v0.55): em 60 artigos novos, parágrafos que saem inteiros 78,3% → 94,4%, linhas de tabela no meio do texto 86,1% → 0,9%, nenhuma letra lida some ([AUDIT](../v0.55/AUDIT.md)); linha com duas fontes corrigida na v0.56; sem OCR |
| L25 | T25 | documento longo | PASS | — |
| L26 | T26 | recibo de proveniência | PASS | — |
| L27 | T27 | comparação com baselines | MEASURED_SMALL | v0.24: com e sem Skill empatam em 6 tarefas; nenhuma superioridade; v0.39: ao lado do LanguageTool, em erros colocados, o VozNativa acha 85% dos tipos que cobre e o LanguageTool 92%, com 0,07 e 22,97 alertas por mil palavras em texto publicado ([BENCHMARK](../v0.39/BENCHMARK.md), exploratório) |
| L28 | T28 | juízo humano cego | BLOCKED | pessoas; página no site com 36 pares ([HUMAN_REVIEW](HUMAN_REVIEW.md)) |
| L29 | T29 | detectores isolados | PASS | — |
| L30 | T30 | pesquisa e licenças | PASS | três obras em domínio público; Amadeu Amaral (1920) sem cópia acessível |
| L31 | T31 | Observatory e Context Studio | TESTED_LOCAL | sem mudança de tela |
| L32 | T32 | dogfood recíproco | PASS | v0.14 e leitura na v0.20; nada pedido desde então |
| L33 | T33 | UX e compatibilidade | PARTIAL | Claude Code medido; Codex e Gemini NOT_RUN |
| L34 | T34 | segurança, regressão, desempenho | PASS | redação de segredos corrigida (`c9f46bb`); o erro de uso não repete mais o que foi digitado, que podia ser uma chave (v0.39) |
| L35 | T35 | release e documentação | PASS | candidata; a estável depende de H1 e H2 |

## Gates de qualificação (Q01 a Q13)

| ID | Promessa | Estado | Evidência mais recente e o que falta |
|---|---|---|---|
| Q01 | identidade e rastreabilidade | PASS | esta matriz e o teste dela; G1, L22 e Q02 deixam de se contradizer |
| Q02 | preservação semântica, na parte que as regras verificam | FRESH_HOLDOUT | v0.73: palavra trocada pela oposta, 1.434 de 1.609 trocas plantadas apontadas, contra 493, com 2 perguntas erradas em 2.059 reescritas ([AUDIT](../v0.73/AUDIT.md)); trocas de valor fechado em texto novo: 96,7% a 100% apontadas por classe, 1 alerta novo em 341 grafias equivalentes, 4.691 linhas do R9 sem perda (v0.39 e v0.40); citações longas (v0.26) e de sinais misturados (v0.27). O sentido como um todo é G1 e Q10 |
| Q03 | qualidade editorial comparada | MEASURED_SMALL | ganho sobre o modelo na v0.12; empate nas tarefas da v0.24 |
| Q04 | diagnóstico e falsos alarmes | PARTIAL | v0.79: 56 de 437 e 32 de 350 avisos falsos em textos inteiros novos; 1 correção automática errada em 9, corrigida ([AUDIT](../v0.79/AUDIT.md)); v0.76: em 1.079 textos inteiros novos, 58 de 460 avisos falsos, ou 12,6%, com limite de 8%: **reprovou** ([AUDIT](../v0.76/AUDIT.md)); v0.71: em 1.298 textos inteiros novos, 35 de 418 avisos falsos, ou 8,4%, com limite de 8%: **reprovou**, e três regras viraram nota ([AUDIT](../v0.71/AUDIT.md)); falta uma medida abaixo do limite; segunda conferência da v0.24: 251 textos novos, 10 deslizes reais mantidos, alarmes falsos 11 → 6; v0.25: 314 textos novos, sinais publicados idênticos; v0.35: aviso de "Tem" por "há" só com sinal claro, 165 de 166 falsos sorteados somem e 27 de 37 certos também; v0.36: aviso de "para mim" antes de infinitivo, na segunda conferência, 173 de 176 falsos sorteados somem e 14 de 66 certos também; v0.37: aviso de mudança de tempo verbal, na segunda conferência, 296 de 296 falsos sorteados somem e 5 de 16 certos também |
| Q05 | privacidade e licença | ACCEPTED_RISK | histórico aceito em 21/12/2026; redação reforçada na v0.24 |
| Q06 | ativação e hosts | PARTIAL | Claude Code; falha registrada em pedido só de época ou região |
| Q07 | conhecimento, atlas e voz | PARTIAL | atlas TESTED_LOCAL; piloto humano de voz não executado |
| Q08 | documentos nativos | PASS | ver L24 |
| Q09 | isolamento de detectores | PASS | — |
| Q10 | juízo humano independente | BLOCKED | pessoas |
| Q11 | dogfood recíproco | PASS | v0.12 e v0.14 |
| Q12 | suíte, pacote, desempenho | PASS | suíte, wheel e CI final |
| Q13 | decisão honesta de release | PASS | candidata, não estável |

## Pacotes da v0.12 (VN12, E, VO)

| ID | Promessa | Estado | Nota |
|---|---|---|---|
| VN12-01 | reconciliação | PASS | — |
| VN12-02 | qualidade editorial | PARTIAL | sem humano |
| VN12-03 | leitura native-first | PASS | — |
| VN12-04 | DOCX seguro | PASS | v0.102: correções como controle de alterações; 4.948 em 29 arquivos públicos, nenhuma errada ([AUDIT](../v0.102/AUDIT.md)); v0.101: também a nota de rodapé; 84 de 84 correções em 39 arquivos públicos, 1 arquivo reprovado na primeira medida e corrigido ([AUDIT](../v0.101/AUDIT.md)); v0.99: também em parágrafo com itálico, link, nota ou citação; 1.198 de 1.208 correções em 40 arquivos públicos, nenhuma errada ([AUDIT](../v0.99/AUDIT.md)) |
| VN12-05 | qualificação e UX | PARTIAL | outros hosts |
| VN12-06 | templates e ciência | TESTED_LOCAL | — |
| VN12-07 | voz autoral | TESTED_LOCAL | qualidade depende de H1 |
| VN12-08 | Observatory | TESTED_LOCAL | — |
| E01 | reconciliar o PR 4 | PASS | — |
| E02 | avaliação semântica independente | PARTIAL | sem juiz cego de outro fornecedor desde a 0.13 |
| E03 | meta-avaliação e mutação | PARTIAL | — |
| E04 | contexto aberto | TESTED_LOCAL | ver L04 |
| E05 | documentos nativos | PASS | — |
| E06 | identidade e ativação | PARTIAL | ver Q06 |
| E07 | metamórfico e diferencial | PASS | R9 em cada mudança do `compare` |
| E08 | durabilidade e custo | PASS | evidência selada |
| E09 | governança de corpus | PARTIAL | medição de documentos privados com barreira de publicação ([PRIVATE_PILOT](../../evaluation/PRIVATE_PILOT.md)) |
| E10 | ecossistema | PASS | — |
| VO-01 | autoridade dos sinais | PARTIAL | — |
| VO-02 | auditoria de testes e dados | PASS | — |
| VO-03 | contexto, voz, regional, templates | TESTED_LOCAL | — |
| VO-04 | Skill e qualidade editorial | MEASURED_SMALL | — |
| VO-05 | privacidade, documentos, integração | PASS | — |

## Lacunas nomeadas

| ID | Promessa | Estado | Nota |
|---|---|---|---|
| V011-GAP-14 | lista ampliada de marcadores | NOT_ADOPTED | por decisão: sem regra lexical nova |
| V011-GAP-26 | entidade derivada em condensação | NOT_ADOPTED | por decisão |
| V011-GAP-34 | bloco de condensação no redator | NOT_ADOPTED | duas tentativas medidas (v0.11, v0.13); só conjunto novo com juízes humanos reabre |
| V011-GAP-36 | substituição no lugar | PASS | corrigida na v0.12 |
| V105-GAP-18 | gênero desconhecido | ACCEPTED_RISK | — |
| V105-GAP-23 | NO_CHANGE no braço sem juiz | PASS | explicada na 0.13 |
| GATE-LOC | portão de privacidade com localização | NOT_ADOPTED | conflita com o portão atual, que não ecoa o valor |
| REPLAY-277 | replay das 277 saídas da v0.11 | N/A | arquivos perdidos; não há o que reexecutar |

## Itens da 0.13 (I-01 a I-22)

| ID | Promessa | Estado | Nota |
|---|---|---|---|
| I-01 | auditoria retroativa da primeira janela | PASS | — |
| I-02 | ordem temporal, conteúdo trocado, papéis | PASS | — |
| I-03 | qualificação do juiz como instrumento | PASS | — |
| I-04 | condensação, A/B | NOT_ADOPTED | ver V011-GAP-34 |
| I-05 | Observatory com três versões | TESTED_LOCAL | — |
| I-06 | templates e texto científico | PARTIAL | normas da ABNT dependem de uma pessoa |
| I-07 | corpus real ampliado | PARTIAL | dois conjuntos novos nesta rodada |
| I-08 | atlas e épocas | TESTED_LOCAL | — |
| I-09 | voz calibrada v3 | NOT_ADOPTED | a capacidade por contexto ficou |
| I-10 | hosts | PARTIAL | — |
| I-11 | campanha com juiz cego | MEASURED_SMALL | sem juiz cego |
| I-12 | dogfood e qualificação final | PASS | — |
| I-13 | CI final, merge, tag e pre-release | PASS | — |
| I-14 | estável 1.0 | BLOCKED | H1 e H2 |
| I-15 | juiz em texto real | MEASURED_SMALL | a omissão alinhada que saiu daqui chega às pontas do texto (`efa5889`) |
| I-16 | uso do `compare` pelo agente | MEASURED_SMALL | — |
| I-17 | hook de parada | NOT_ADOPTED | — |
| I-18 | diagnóstico em erros injetados | PASS | — |
| I-19 | dívidas de leitura ("uma hora e meia", "RS") | PASS | — |
| I-20 | roteador em jornalismo | NOT_ADOPTED | — |
| I-21 | entidade derivada | NOT_ADOPTED | sem conjunto medido, sem regra |
| I-22 | Codex e Gemini | BLOCKED | Codex encerrado pelo mantenedor; Gemini ausente |

## Fila da v0.14 (A a E)

| ID | Promessa | Estado | Nota |
|---|---|---|---|
| A1 | contrato do harness do juiz | TESTED_LOCAL | — |
| A2 | omissão de fala em diálogo longo | TESTED_LOCAL | ampliado pela F1 desta rodada |
| A3 | política de evidência durável | PASS | — |
| A4 | registro de normas: sem fonte não é "não se aplica" | TESTED_LOCAL | as 29 edições do Enem, treze outras provas e quatro universidades, por ano; em dez perguntas novas, 30 de 30 respostas certas, contra 14 sem a Skill e com web ([v0.84](../v0.84/AUDIT.md)); sobre o Enem antigo, 16 de 16, contra 12 ([AUDIT](../v0.86/AUDIT.md)) |
| A5 | discrepâncias de documentação | PASS | — |
| A6 | uso do `compare` antes de entregar | MEASURED_SMALL | — |
| A7 | diagnóstico em conjunto novo congelado | FRESH_HOLDOUT | medido desde a v0.15 em conjuntos novos |
| A8 | Q05, exposição no histórico | ACCEPTED_RISK | Q05 |
| B1 | atlas: contrato de atestação | TESTED_LOCAL | — |
| B2 | épocas e filologia | TESTED_LOCAL | — |
| B3 | gêneros abertos | PASS | — |
| B4 | condensação | NOT_ADOPTED | ver V011-GAP-34 |
| B5 | templates e normas | TESTED_LOCAL | — |
| B6 | voz por canal, gênero e época | TESTED_LOCAL | capacidade |
| B7 | conhecimento desconhecido, contraditório ou vencido | TESTED_LOCAL | — |
| B8 | Context Studio | TESTED_LOCAL | — |
| B9 | hosts e instalação limpa | PARTIAL | outros hosts |
| C1 | campanha ao vivo | MEASURED_SMALL | — |
| C2 | pacote de revisão humana | BLOCKED | pessoas; pacote refeito na v0.39 |
| D1 | dogfood | PASS | — |
| E1 | matriz de promessas | PASS | — |
| E2 | qualificação e publicação | PASS | — |

## Pessoas e fontes

| ID | Promessa | Estado | Ação que destrava |
|---|---|---|---|
| H1 | revisão humana cega | BLOCKED | convidar pessoas de fora para a página `revisao/` do site |
| H2 | holdout independente | BLOCKED | convidar alguém de fora para a página `pedidos/` do site |
| H3 | conversa, comunidades digitais, DF e regionalidade de 1932 a 1993 | BLOCKED | fonte datada com licença; as já descartadas, com o motivo, estão em [SOURCES](../v0.54/SOURCES.md) |

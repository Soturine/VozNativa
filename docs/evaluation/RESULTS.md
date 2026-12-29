# Todas as medidas

Cada linha é uma medida em texto que o projeto não tinha lido, com o valor da versão anterior, o da nova e a auditoria que diz como foi feita. As linhas não se somam: cada versão usou textos e critérios próprios. As da 0.9 e da 0.10 usam frases escritas para o teste, e não textos publicados. Versão que não aparece não melhorou nenhuma medida deste tipo ou só foi medida em texto que o projeto já conhecia. As que melhor resumem o programa estão no [README](../../README.md#resultados).

| Medida em texto novo | Antes | Depois | Versão |
|---|---|---|---|
| frases escondidas em arquivos Word e PDF públicos, para dar ordens a quem revisa com IA, que o programa acha | não havia | 196 de 196 | [0.108](../releases/v0.108/AUDIT.md) |
| dúvidas que o agente conta na resposta e põe também num comentário do Word | 2 de 6 | 14 de 16 | [0.107](../releases/v0.107/AUDIT.md) |
| comentários no lugar exato, segundo o próprio Word, em 25 arquivos públicos | não havia | 554 de 554 | [0.106](../releases/v0.106/AUDIT.md) |
| palavras de notas de rodapé que podem ser corrigidas, em 39 arquivos Word públicos | 0 de 2.509 | 2.491 de 2.509 | [0.101](../releases/v0.101/AUDIT.md) |
| avisos falsos em artigos: todos os avisos, e só os que o programa marca como `firm` | 14 de 322 | 3 de 194 | [0.100](../releases/v0.100/AUDIT.md) |
| palavras que podem ser corrigidas em 40 arquivos Word públicos | 74% | 97% | [0.99](../releases/v0.99/AUDIT.md) |
| avisos falsos em artigos científicos (não melhorou) | 33 de 238 | 39 de 256 | [0.98](../releases/v0.98/AUDIT.md) |
| descuidos de concordância postos em frases certas que o programa aponta, de 2.000 | 555 | 1.583 | [0.92](../releases/v0.92/AUDIT.md) |
| avisos falsos em textos publicados, nos que foram lidos | 27 de 351 | 21 de 344 | [0.91](../releases/v0.91/AUDIT.md) |
| descuidos de quem escreve como fala que o programa aponta, de 1.036 | 372 | 761 | [0.90](../releases/v0.90/AUDIT.md) |
| palavras sem acento que o programa aponta em texto de fórum, de 10.981 | 9.194 | 10.105 | [0.89](../releases/v0.89/AUDIT.md) |
| descuidos de quem escreve com pressa que o programa aponta, de 1.044 | 203 | 804 | [0.88](../releases/v0.88/AUDIT.md) |
| descuidos comuns postos em frases publicadas que o programa aponta, de 1.379 | 754 | 861 | [0.87](../releases/v0.87/AUDIT.md) |
| resumos certos que o programa reprova, em 773 | 273 | 133 | [0.83](../releases/v0.83/AUDIT.md) |
| acusações que o agente deixa contadas como fato, em 154 resumos | 12 | 4 | [0.82](../releases/v0.82/AUDIT.md) |
| perguntas sobre provas registradas que o agente responde certo: só com busca na web, e com a Skill chamada | 14 de 30 | 30 de 30 | [0.84](../releases/v0.84/AUDIT.md) |
| frases que o agente muda sem precisar em 136 resumos que já estavam certos | 804 | 381 | [0.80](../releases/v0.80/AUDIT.md) |
| achados certos de "chego as 8h" e "por ai" | não havia | 113 de 120 | [0.78](../releases/v0.78/AUDIT.md) |
| achados certos de "não sei porque", "a cidade que eu moro", "os mesmo critérios" e "cuja foi premiada" | não havia | 228 de 238 | [0.77](../releases/v0.77/AUDIT.md) |
| achados certos de "sua mensagens", "bastante pessoas", "embora ele é" e "as milhares" | não havia | 219 de 225 | [0.75](../releases/v0.75/AUDIT.md) |
| achados certos de "quanto a história do bairro", "há 20 km", "tão pouco" e "foi entregado" | não havia | 170 de 177 | [0.74](../releases/v0.74/AUDIT.md) |
| palavra trocada pela oposta numa reescrita, e apontada | 493 de 1.609 | 1.434 de 1.609 | [0.73](../releases/v0.73/AUDIT.md) |
| achados certos de "casos onde", "foi eu que", "que você gosta" e "mal educada" | não havia | 148 de 155 | [0.72](../releases/v0.72/AUDIT.md) |
| achados certos de hífen, lugar do pronome e vírgula entre sujeito e verbo | não havia | 283 de 286 | [0.70](../releases/v0.70/AUDIT.md) |
| achados certos de falta de acento e de erro de grafia ("voce", "excessão") | não havia | 323 de 333 | [0.69](../releases/v0.69/AUDIT.md) |
| achados certos de "bom censo", "a medida que", "devem haver", "dois pão" e parecidos | 39 avisos, 36 deles sem a forma certa | 259 de 269 | [0.68](../releases/v0.68/AUDIT.md) |
| achados certos de "se ele propor", "tinha chego", "cujo o", "das 8h as 18h" e outros treze descuidos | não havia | 438 de 441 | [0.66](../releases/v0.66/AUDIT.md) |
| achados certos de "esta sendo", "mais ele não", "nada haver", "derrepente" e outros quatro descuidos | não havia | 368 de 379 | [0.65](../releases/v0.65/AUDIT.md) |
| achados certos de "ainda sim", "graças as doações", "os alunos tem" e outros cinco descuidos | não havia | 464 de 481 | [0.64](../releases/v0.64/AUDIT.md) |
| resumos e mensagens que reprovam na conferência, sem deixar passar valor inventado | 50 de 366 | 41 de 366 | [0.63](../releases/v0.63/AUDIT.md) |
| duas pessoas trocadas entre si no resumo, e apontadas | 38 de 155 | 95 de 155 | [0.62](../releases/v0.62/AUDIT.md) |
| números postos no lugar de outro do original, e apontados | 348 de 510 | 409 de 510 | [0.61](../releases/v0.61/AUDIT.md) |
| pontos a conferir num resumo pedido, na metade dos textos | 6 | 4 | [0.59](../releases/v0.59/AUDIT.md) |
| resumos em que ele pergunta se palavras trocaram de lado | 191 de 514 | 22 de 514 | [0.58](../releases/v0.58/AUDIT.md) |
| achados certos de "devido as", "a dois anos atrás", "os mesmo artigos" e "existe muitos" | não havia | 388 de 392 | [0.57](../releases/v0.57/AUDIT.md) |
| respostas que negam a comparação que a sessão fez | 26 de 268 | 0 de 274 | [0.56](../releases/v0.56/AUDIT.md) |
| parágrafos de um PDF que saem inteiros | 2.493 de 3.184 | 3.005 de 3.184 | [0.55](../releases/v0.55/AUDIT.md) |
| linhas de tabela de PDF no meio do texto a corrigir | 596 de 692 | 6 de 692 | [0.55](../releases/v0.55/AUDIT.md) |
| nome trocado por outro num resumo: a falha diz qual é o nome errado | 2 de 120 | 103 de 120 | [0.53](../releases/v0.53/AUDIT.md) |
| afirmação da notícia que o resumo vira ao contrário, reprovada (desde a [0.80](../releases/v0.80/AUDIT.md), parte é pergunta ao agente) | 68 de 95 | 82 de 95 | [0.52](../releases/v0.52/AUDIT.md) |
| resumos e e-mails da Skill que o verificador ainda reprovava, em outras 160 notícias | 49 de 232 | 44 de 232 | [0.51](../releases/v0.51/AUDIT.md) |
| pedidos com pressa em que o agente usou a Skill | 104 de 128 | 117 de 128 | [0.50](../releases/v0.50/AUDIT.md) |
| respostas da Skill que citavam status ou código de alerta | 96 de 144 | 1 de 144 | [0.49](../releases/v0.49/AUDIT.md) |
| resumos e e-mails curtos da Skill que o verificador reprovava | 61 de 159 | 42 de 159 | [0.47](../releases/v0.47/AUDIT.md) |
| textos em que só enganos plantados foram corrigidos e que recebiam alerta falso | 47 de 760 | 8 de 760 | [0.45](../releases/v0.45/AUDIT.md) |
| sessões da Skill com um comando barrado pelo host | 30 de 64 | 0 de 64 | [0.43](../releases/v0.43/AUDIT.md) |
| palavras, em média, num recado ou e-mail pedido como curto | 134 | 85 | [0.43](../releases/v0.43/AUDIT.md) |
| e-mails, resumos e explicações para leigo com erro de fato, feitos por um agente com a Skill | 14 de 72 | 2 de 72 | [0.42](../releases/v0.42/AUDIT.md) |
| textos antigos em que a Skill consulta a grafia da época antes de corrigir | 2 de 20 | 20 de 20 | [0.41](../releases/v0.41/AUDIT.md) |
| textos antigos com só a grafia atualizada que recebiam alerta falso | 54 de 97 | 6 de 97 | [0.40](../releases/v0.40/AUDIT.md) |
| avisos de plural ("os livro") que estavam errados, nos que foram lidos | 170 de 391 | 13 de 140 | [0.40](../releases/v0.40/AUDIT.md) |
| palavra apagada numa citação que atravessa parágrafos, percebida | 0 de 153 | 153 de 153 | [0.39](../releases/v0.39/AUDIT.md) |
| mês trocado por outro, percebido | 9 de 60 | 58 de 60 | [0.39](../releases/v0.39/PLAN_VALUES.md) |
| "deve-se" no lugar de "pode-se", percebido | 0 de 53 | 53 de 53 | [0.39](../releases/v0.39/PLAN_VALUES.md) |
| avisos de mudança de tempo verbal que estavam errados, nos que foram lidos | 296 de 300 | 9 de 60 | [0.37](../releases/v0.37/AUDIT.md) |
| avisos de "para mim" antes de verbo que estavam errados, nos que foram lidos | 176 de 242 | 3 de 55 | [0.36](../releases/v0.36/AUDIT.md) |
| palavra repetida apagada sem perguntar | 2.082 | 0 | [0.35](../releases/v0.35/AUDIT.md) |
| avisos de "Tem" no lugar de "Há" que estavam errados, nos que foram lidos | 166 de 203 | 8 de 38 | [0.35](../releases/v0.35/AUDIT.md) |
| correções de "fazer" e "haver" que estragavam um plural certo, com registro formal | 79 de 354 | 1 de 236 | [0.33](../releases/v0.33/AUDIT.md) |
| citações que atravessam parágrafos alteradas pela correção automática | 138 de 178 | 0 de 178 | [0.29](../releases/v0.29/AUDIT.md) |
| citações com aspas misturadas (“assim") alteradas pela correção automática | 65 de 87 | 0 de 87 | [0.27](../releases/v0.27/AUDIT.md) |
| palavra apagada dentro de citação longa, percebida | 6 de 83 | 83 de 83 | [0.26](../releases/v0.26/AUDIT.md) |
| citações alteradas pela correção automática | 25 de 124 | 0 de 124 | [0.25](../releases/v0.25/AUDIT.md) |
| erros de crase injetados, percebidos | 186 de 206 | 203 de 206 | [0.24](../releases/v0.24/PROMISE_MATRIX.md) |
| trocas em número escrito com "x" ("1x0", "10x15 cm") que o programa percebe | 4 de 13 | 13 de 13 | [0.23](../releases/v0.23/AUDIT.md) |
| avisos falsos de gramática em notícias e artigos publicados | 3 de 10 | 1 de 8 | [0.19](../releases/v0.19/AUDIT.md) |
| sugestões de mudança sem motivo, ou que mudariam o sentido, em artigos de 2020 | 25 de 87 | 17 de 76 | [0.18](../releases/v0.18/AUDIT.md) |
| sugestões de mudança sem motivo, ou que mudariam o sentido, em artigos de 2021 | 42 de 122 | 23 de 99 | [0.17](../releases/v0.17/AUDIT.md) |
| sugestões de mudança sem motivo, ou que mudariam o sentido, em artigos de 2022 | 46 de 127 | 35 de 104 | [0.16](../releases/v0.16/AUDIT.md) |
| cautela reescrita com o mesmo sentido ("sugerem" por "apontam"), acusada como erro | 15 de 18 | 0 de 18 | [0.15](../releases/v0.15/AUDIT.md) |
| avisos de gramática em notícias e livros publicados | 17 | 7 | [0.13](../releases/v0.13/AUDIT.md) |
| avisos falsos em frases de teste que diziam a mesma coisa | 5 de 10 | 0 de 10 | [0.10](../releases/v0.10/EVALUATION.md) |
| mudanças de sentido que o programa percebe em frases de teste | 4 de 18 | 18 de 18 | [0.9](../releases/v0.9/EVALUATION.md) |

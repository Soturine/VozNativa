# Plano da v0.56: o original que cita outra língua, e a resposta que nega a conferência feita

Aberta em 27/12/2026, durante a conferência da v0.55, por ordem permanente do mantenedor. Este plano foi gravado antes do sorteio.

## Os defeitos

**A resposta (N9).** Em 2.061 sessões reais das v0.51 a v0.54 que rodaram o `compare`, 124 respostas (6%) dizem à pessoa que a comparação não foi feita. Em 108 delas a comparação foi o último passo, então a frase é falsa. A própria Skill a ensinava: "**Não rodou nenhuma?** A frase é 'Não comparei com o original pelo programa; conferi lendo.'".

**A outra língua (N22).** Na v0.54, 23 de 79 resumos de ensaio reprovaram, contra 5 de 79 de discurso. Li as causas: os ensaios citam blogs em inglês, espanhol e eslovaco. O resumo traduz, e o "3 de maio" de "May 3" e o "não" de "no one was allowed" pareciam inventados.

**A página do `compare`.** Dizia "está no texto e não no original" de um valor que o original traz dentro de uma citação. E "art. 53" não era reconhecido como o "artigo 53" da citação.

**O PDF (PDF2).** Duas fontes do mesmo tamanho podem ter caixas de alturas diferentes. A linha com as duas parecia mudar de tamanho, e o parágrafo era partido. No mesmo tipo de arquivo, "fi" vinha com os bytes trocados ("classi昀椀cadas").

## A mudança

1. **Skill:** a frase sai. No lugar: "Ainda não rodou, ou mexeu no texto depois de rodar? Rode agora, antes de responder."
2. **`compare`, só com corte pedido:** data, hora, número, negação e possibilidade dos trechos em inglês e espanhol são lidos como o português os escreve. O valor traduzido vira pergunta ("veja se a tradução está certa"), não falha. O "não" só conta como do original quando fala de algo que o trecho em português não diz.
3. **A página avisa** que o original tem trechos em outra língua e que a comparação quase não os lê, com o primeiro deles.
4. **A página diz onde o valor está**: dentro de uma citação, ou em outra língua. "Art.", "p.", "cap.", "inc." e "séc." valem pela palavra inteira.
5. **PDF:** a altura da letra segue a que a página mais usa para aquele tamanho de fonte; os bytes trocados voltam ao lugar.

## Desenvolvimento

| | antes | depois |
|---|---|---|
| resumos de ensaio da v0.54 que reprovam (79) | 23 | 10 |
| outros textos das v0.52 a v0.54 que mudam de resultado (977) | — | 0 |
| sessões que comparam e negam (60 pedidos já usados, 20 deles escolhidos porque negavam) | 20 | 0 de 53 |
| parágrafos inteiros nos 60 artigos da conferência da v0.55 | 3.005 de 3.184 | 3.058 |
| parágrafos inteiros nos 38 artigos de desenvolvimento | 1.745 de 1.903 | 1.747 |

De 700 alterações plantadas que a versão anterior apontava com um alerta próprio, 4 passam: três são um "não" ou um "talvez" posto num texto cujo original nega ou duvida em inglês. É o limite da ideia, e a razão do aviso na página.

## Conferência

Depois deste commit:

- `v056_other_language.py draw`: 80 ensaios que nenhuma sessão usou, com 20 palavras ou mais em outra língua, e 40 notícias; um resumo e uma mensagem de cada um, com pedidos novos. As 240 sessões rodam com a Skill nova; 120 delas, uma por texto, também com a da v0.55.
- `v055_pdf_pairs.py collect`: 40 artigos novos em PDF.

### Critérios

**Resposta**

1. Sessões que rodam o `compare` e negam: no máximo **1%** das que rodam.
2. Sessões que rodam e contam que compararam ou conferiram: pelo menos **90%**.
3. Texto editado depois da última comparação: no máximo **10%** das que rodam (eram 7%).
4. Textos entregues que reprovam, nas mesmas 120 tarefas e lidos pelo mesmo `compare`: no máximo **5 pontos** a mais que com a Skill da v0.55.

**Outra língua**

5. Resumos e mensagens de ensaio que reprovam: queda de pelo menos **um terço**.
6. Texto que reprova só na versão nova: **zero**.
7. Leio todos os textos liberados ao lado do original. Texto liberado com fato errado que a versão anterior apontava: **zero**.
8. Alteração plantada com alerta próprio na versão anterior e sem nenhum na nova: no máximo **1%** de todas, e **5%** dos dígitos trocados num texto liberado.
9. Sem pedido de corte: relatórios **iguais**.
10. Tempo do `compare` com corte pedido: no máximo **15%** a mais.

**PDF**

11. Parágrafos inteiros: **não menos** que a v0.55 no total, e nenhum artigo perde mais de **2**.
12. Letras lidas que somem: **zero**. Linhas de tabela no texto: no máximo **5** a mais. Tempo: no máximo **50%** a mais.

As três partes são julgadas em separado. A que falhar sai, ou tem uma segunda tentativa com textos novos.

## Primeira conferência: a resposta e a outra língua reprovaram

360 sessões, 353 textos lidos pelo `compare`.

| critério | limite | resultado | |
|---|---|---|---|
| 1. nega a comparação que fez | 1% | 0 de 211 (Skill anterior: 6 de 103) | passou |
| 2. conta que comparou | 90% | 207 de 211 | passou |
| 3. editou depois de comparar | 10% | 13 de 211 | passou |
| 4. reprovam a mais que com a Skill anterior, nas mesmas tarefas | 5 pontos | 32 contra 21 de 113: 9,7 pontos | **falhou** |
| 5. ensaios que reprovam | −1/3 | 79 → 59: −25% | **falhou** |
| 6. reprova só na nova | 0 | 0 | passou |
| 8. alterações que passam | 1% | 19 de 1.570: 1,2% | **falhou** |
| 9. sem corte, relatório igual | sim | sim | passou |

O que a leitura mostrou:

- **Nomes.** "Turcomenistão", "Joanesburgo", "Espanha" e "Suprema Corte" eram invenção para o `compare`, porque o original os traz em inglês.
- **"Não" solto.** Bastava haver uma negação em inglês em qualquer lugar do original para um "não" novo passar. Agora a frase do resumo precisa ter duas palavras em comum com o trecho que nega.
- **Lista numerada.** O "1." de um resumo em tópicos era número inventado, com ou sem outra língua.
- **O aviso convidava a desistir.** A página dizia que a comparação "quase não lê" esses trechos, e as sessões novas usaram isso para entregar o texto reprovado. Em 29 das 240 a comparação nem rodou.

### Segunda tentativa

Congelada neste commit, antes do sorteio. `v056_other_language.py second`: 100 artigos do Global Voices que nenhum corpus do projeto usou e 40 notícias, com pedidos novos. As duas versões da Skill fazem **as mesmas 280 tarefas**: na primeira vez eram 113 pares, e o acaso sozinho já valia quase 5 pontos.

Os critérios 1 a 10 são os mesmos. O 8 passa a contar também o nome de um lugar trocado por outro: no máximo **1%** passa. No conjunto da primeira conferência, que agora é de desenvolvimento, os ensaios reprovados caem de 79 para 40, e 9 de 1.570 alterações passam, sem contar 655 nomes trocados, dos quais nenhum passa.

Se a parte falhar de novo, ela sai.

## Segunda conferência: passou

560 sessões: as mesmas 280 tarefas com as duas versões da Skill, em 100 ensaios e 40 notícias que nenhuma rodada usou.

| critério | limite | resultado |
|---|---|---|
| 1. nega a comparação que fez | 1% | 0 de 274 (Skill anterior: 26 de 268) |
| 2. conta que comparou | 90% | 271 de 274 (98,9%; antes, 240 de 268) |
| 3. editou depois de comparar | 10% | 26 de 274 (9,5%; antes, 30 de 268) |
| 4. reprovam a mais que com a Skill anterior | 5 pontos | 40 de 256 contra 49 de 258: 3,4 pontos **a menos** |
| 5. ensaios que reprovam | −1/3 | 112 → 68 de 385: −39% |
| 6. reprova só na nova | 0 | 0 |
| 7. fato errado liberado | 0 | 0; li os 46 textos liberados ao lado do original |
| 8. alterações plantadas que passam | 1% | 3 de 4.221; nomes de lugar, 0 de 1.089; dígitos em texto liberado, 0 de 103 |
| 9. sem corte, relatório igual | sim | sim |
| 10. tempo do `compare` | +15% | −8% |

**PDF**, em 40 artigos novos: parágrafos inteiros iguais (2.059), letra lida que some, 0, linha de tabela a mais, 0, um artigo com um parágrafo a menos, tempo +30%. Passou.

Durante a conferência apareceu um defeito que não é da regra: `compare --plain` parava com erro quando o texto dizia a negação de outro jeito. Foi corrigido, com teste.

## O que isso não prova

- Um único modelo escreve as sessões, e quem lê os textos liberados é quem escreveu a regra.
- Só inglês e espanhol são lidos. De outra língua, a página só avisa.
- A tradução em si ninguém confere: isso continua com a pessoa.

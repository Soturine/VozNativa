# Plano da v0.60: o nome no lugar de outro

Aberta em 27/12/2026, durante as conferências da v0.58 e da v0.59, por ordem permanente do mantenedor. Este plano foi gravado antes de a conferência rodar.

## O defeito

O item N20 da fila. Num resumo pedido, trocar entre si duas pessoas do próprio original deixa todas as palavras no lugar: "o ministro da Fazenda, Rui Prado", quando a ministra é Ana Couto. Em 2.003 textos entregues por sessões reais plantei essa troca 333 vezes, e o `compare` só dizia alguma coisa em 108 (32%).

## A mudança

Uma pergunta nova, `name_traded`, com três jeitos de olhar:

1. **O cargo.** Quem é "o prefeito de Vila Serena" no original, e quem é no texto.
2. **As palavras em volta do nome.** O original as diz de outra pessoa, numa frase em que esta não aparece.
3. **Dois nomes da mesma frase**, cada um com as palavras que eram do outro.

É sempre pergunta, nunca falha. A página diz: no original, "prefeito de Vila Serena" não é Davi Moura, e sim Rui Prado. Vale com e sem corte pedido. Sigla e nome por extenso, sobrenome e nome completo contam como o mesmo.

## Desenvolvimento

Os 2.003 textos entregues das v0.51 a v0.54, já lidos naquelas rodadas.

| | antes | depois |
|---|---|---|
| duas pessoas trocadas entre si, 333 | 108 | 253 (76%) |
| dois órgãos trocados, 204 | 63 | 90 (44%) |
| dois lugares trocados, 418 | 245 | 272 (65%) |
| texto sem troca plantada que recebe a pergunta | — | 8 |
| texto que muda de resultado | — | 0 |

Uma tentativa de olhar também a frase vizinha dobrou os alarmes falsos e quase não achou mais trocas. Ficou de fora.

## Conferência

Depois deste commit, `v060_names.py` nos textos entregues na segunda conferência da v0.56. Eles nunca foram usados para esta regra. Leio todas as perguntas novas.

### Critérios

1. Textos sem troca plantada que recebem uma pergunta **errada**: no máximo **1%**.
2. Duas pessoas trocadas entre si: o `compare` diz alguma coisa em pelo menos **60%**, e em pelo menos **20 pontos** a mais que a v0.59.
3. Órgãos e lugares trocados: **não menos** que a v0.59.
4. Outro alerta que muda, ou texto que passa a reprovar ou deixa de reprovar: **zero**.
5. Tempo do `compare`: no máximo **5%** a mais.

Se um critério falhar, a regra sai ou tem uma segunda tentativa com textos novos.

## Primeira conferência: reprovou no critério 2

514 textos entregues na segunda conferência da v0.56.

| critério | limite | resultado | |
|---|---|---|---|
| 1. pergunta errada em texto sem troca | 1% | 1 de 514 (0,2%) | passou |
| 2. duas pessoas trocadas entre si | 60% e +20 pontos | 23 → 30 de 39: 77%, mas só +18 pontos | **falhou** |
| 3. órgãos e lugares | não menos | 4 → 4 de 5; 60 → 63 de 74 | passou |
| 4. outro alerta, ou texto que muda de resultado | 0 | 0 | passou |

Eram poucas trocas de pessoas, porque esses ensaios citam pouca gente, e a versão anterior já dizia algo em mais da metade. A leitura das que passaram mostrou três causas que são da regra:

- **"A presença do ministro da Saúde, Eduardo Pazuello"** era lido como "o assessor do ministro, Fulano", e o cargo ficava sem dono.
- **"Ex-presidente dos Estados Unidos" e "presidente francês"** contavam como o mesmo cargo.
- **Fidel e Raúl Castro** contavam como a mesma pessoa, por causa do sobrenome.

### Segunda tentativa

Congelada neste commit. Os critérios são os mesmos, com mais trocas e textos com mais gente:

- 200 sessões novas, um resumo e uma mensagem de cada um de 100 artigos do Global Voices que nenhuma rodada usou e que citam duas pessoas ou mais (`v060_draw.py`). O sorteio já foi feito, e nenhum texto foi lido. Valem para os cinco critérios.
- Para o critério 2, também os resumos das v0.42 a v0.49, em que nenhuma troca foi plantada até hoje. São cerca de 380 trocas de pessoas.

Nos textos de desenvolvimento, que agora são 2.164, a pergunta aparece em 9 sem troca plantada, e a troca de pessoas é vista em 261 de 335 (78%; antes, 112).

Se um critério falhar de novo, a regra sai.

## Segunda conferência: reprovou no critério 1, e a regra saiu

188 textos das 200 sessões novas, e 1.244 resumos das v0.42 a v0.49.

| critério | limite | resultado | |
|---|---|---|---|
| 1. pergunta errada em texto sem troca, nas sessões novas | 1% | 4 de 188: 2,1% | **falhou** |
| 2. duas pessoas trocadas entre si | 60% e +20 pontos | 156 → 341 de 505: 31% → 68% | passou |
| 3. órgãos e lugares | não menos | 62 → 89 de 170; 194 → 210 de 367 | passou |
| 4. outro alerta, ou texto que muda de resultado | 0 | 0 | passou |
| 5. tempo do `compare` | +5% | +7% sobre a v0.59, em tempo de processador | **falhou** |

As quatro perguntas erradas têm causa clara:

- "o presidente dos Estados Unidos Donald Trump", sem vírgula, virou um nome só;
- "Herói Mundial da Liberdade de Imprensa" foi lido como pessoa, e tomou o cargo do jornalista que vem logo depois;
- um título em maiúsculas ("UM DIA NA HISTÓRIA") foi lido como nome;
- "o Rei" no original é "Juan Carlos" no texto, e a frase também cita outro nome.

O plano dizia que a regra sairia se um critério falhasse de novo. Ela saiu. O ganho é grande, e o defeito continua aberto: o N20 volta para a fila, com essas quatro causas como hipótese e a exigência de textos novos.

## O que isso não prova

- Uma em cada quatro trocas de pessoas ainda passa sem pergunta no desenvolvimento, e mais da metade das trocas de órgãos.
- As trocas são plantadas por programa. Quantas um modelo comete sozinho, isto não mede.
- Quem lê as perguntas é quem escreveu a regra.

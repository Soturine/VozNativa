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

## O que isso não prova

- Uma em cada quatro trocas de pessoas ainda passa sem pergunta no desenvolvimento, e mais da metade das trocas de órgãos.
- As trocas são plantadas por programa. Quantas um modelo comete sozinho, isto não mede.
- Quem lê as perguntas é quem escreveu a regra.

# Plano da v0.61: o número certo no lugar errado

Aberta em 27/12/2026, durante a conferência da v0.60, por ordem permanente do mantenedor. Este plano foi gravado antes de a conferência rodar.

## O defeito

O item N18 da fila dizia que um placar trocado passa como pergunta. Medindo, o defeito é maior. "Um rapaz de **2** anos foi baleado", quando ele tem 21 e o 2 é de outra frase, não recebe nenhum aviso sobre o 2: todos os números estão no original. O `compare` só diz que o 21 sumiu, no meio dos cortes que a pessoa pediu.

## A mudança

Uma pergunta nova, `number_traded`: o original tem "21" junto dessas palavras, e aqui está "2".

- Cada número do texto é posto ao lado de cada número do original do mesmo tipo: dinheiro, porcentagem, ano, dia entre parênteses ou número comum. Valem as palavras em volta, as mais próximas valem mais, e o lado do número conta.
- Se o outro número está no texto e no lugar dele, não há pergunta. Valor arredondado também não é troca.
- **Placar:** "venceu por 3 a 2", quando o original só tem "3 a 1" ou "três a um".

É sempre pergunta, nunca falha, com e sem corte pedido.

## Desenvolvimento

1.650 resumos entregues das v0.51 a v0.54. "Apontado" quer dizer um aviso sobre o número que está ali, ou um texto que passa a reprovar. Dizer só que falta o 21 não conta.

| troca plantada | quantas | antes | depois |
|---|---|---|---|
| um número por outro do original | 561 | 362 (65%) | 452 (81%) |
| dois números do texto trocados entre si | 1.729 | 1.332 (77%) | 1.488 (86%) |
| placar com um gol a mais | 17 | 9 | 15 |

A pergunta aparece em 5 dos 1.650 textos sem troca plantada e em nenhum dos 907 em que não se pediu corte.

## Conferência

Depois deste commit, `v061_numbers.py` em textos nunca usados para esta regra: as 200 sessões da v0.60, que ainda estão rodando, e os resumos das v0.42 a v0.49. Leio todas as perguntas novas.

### Critérios

1. Textos sem troca plantada que recebem uma pergunta **errada**: no máximo **1%**.
2. Número substituído por outro do original: apontado em pelo menos **75%**, e em pelo menos **10 pontos** a mais que a v0.60.
3. Dois números trocados entre si: pelo menos **5 pontos** a mais.
4. Outro alerta que muda, ou texto que passa a reprovar ou deixa de reprovar: **zero**.
5. Textos sem corte pedido das v0.42 a v0.46: pergunta errada em no máximo **1%**.
6. Tempo do `compare`: no máximo **5%** a mais, em tempo de processador.

Se um critério falhar, a regra sai ou tem uma segunda tentativa com textos novos.

## Resultado: passou

1.432 resumos nunca usados para esta regra: 188 das sessões novas da v0.60 e 1.244 das v0.42 a v0.49. Li as dez perguntas novas.

| critério | limite | resultado |
|---|---|---|
| 1. pergunta errada em texto sem troca | 1% | no máximo 9 de 1.432 (0,6%), contando todas como erradas |
| 2. número por outro do original | 75% e +10 pontos | 348 → 409 de 510: 68% → 80% |
| 3. dois números trocados entre si | +5 pontos | 1.192 → 1.276 de 1.439: 83% → 89% |
| 4. outro alerta, ou texto que muda de resultado | 0 | 0 |
| 5. pergunta errada sem corte pedido | 1% | 1 de 760 |
| 6. tempo do `compare` | +5% | +2,1% e +4,6%, em tempo de processador, nas duas ordens |

Os dez placares com um gol a mais foram todos apontados; antes, sete.

## O que isso não prova

- As trocas são plantadas por programa. Quantas um modelo comete sozinho, isto não mede.
- Número escrito por extenso só é lido no placar.
- Quem lê as perguntas é quem escreveu a regra.

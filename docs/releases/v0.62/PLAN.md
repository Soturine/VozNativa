# Plano da v0.62: a pessoa no lugar de outra, terceira tentativa, e a revisão cega nova

Aberta em 27/12/2026, por ordem permanente do mantenedor. Este plano foi gravado antes de as sessões da conferência rodarem.

## Parte 1: a pessoa no lugar de outra (N20)

A regra da [v0.60](../v0.60/PLAN.md) via 68% das trocas de pessoas, contra 31% antes, e saiu porque perguntou errado em 4 de 188 textos novos e custava 7% de tempo.

### O que muda em relação à v0.60

1. **Só pergunta de pessoa, e só quando o original mostra que é pessoa**: nome próprio comum, cargo, idade ou verbo de dizer ao lado. Título em maiúsculas, prêmio, órgão e lugar ficam de fora. Era a causa de três das quatro perguntas erradas.
2. "O presidente dos **Estados Unidos Donald Trump**", sem vírgula, não vira mais um nome só.
3. Se o original chama a pessoa pelo cargo ("o Rei interveio"), a frase conta como falando dela.
4. "Co-fundador" pode ser de muitos; "deputado Fulano", "senador", "vereador" e "professor" sem complemento são tratamento. Não valem como indício de troca.
5. O tempo cresce em linha com o documento. Na primeira versão desta rodada ele crescia ao quadrado, e o teste de crescimento da suíte pegou.

Troca de órgãos e de lugares deixa de ser alvo. Continua como na v0.61.

### Desenvolvimento

3.596 textos entregues em rodadas anteriores, todos já usados.

| | v0.61 | v0.62 |
|---|---|---|
| duas pessoas trocadas entre si, 846 | 261 (31%) | 547 (65%) |
| texto sem troca plantada que recebe a pergunta | — | 1, e a pergunta está certa |
| outro alerta que muda, ou texto que muda de resultado | — | 0 |

A pergunta certa é de um erro do modelo: o resumo chama de ex-presidente quem, no original, ainda era presidente.

### Conferência

240 sessões novas, um resumo e uma mensagem de cada um de 120 artigos do Global Voices que nenhuma rodada usou e que citam duas pessoas ou mais (`v060_draw.py --texts 120 --seed 62`). O sorteio foi feito, e nenhum texto foi lido. Leio todas as perguntas novas.

Critérios:

1. Textos sem troca plantada que recebem uma pergunta **errada**: no máximo **1%**.
2. Duas pessoas trocadas entre si: o `compare` diz alguma coisa em pelo menos **60%**, e em pelo menos **20 pontos** a mais que a v0.61.
3. Órgãos e lugares trocados: **não menos** que a v0.61.
4. Outro alerta que muda, ou texto que passa a reprovar ou deixa de reprovar: **zero**.
5. Tempo do `compare`: no máximo **5%** a mais, em tempo de processador, nas duas ordens.

É a terceira tentativa. Se um critério falhar, a regra sai, e o N20 fecha como não adotado.

## Parte 2: o pacote da revisão cega (H1b)

O pacote da v0.39 tinha 18 pares, abaixo dos 30 que o protocolo pede. O novo tem 36, com e sem a Skill, em pedidos do dia a dia ([HUMAN_REVIEW.md](HUMAN_REVIEW.md)). Eu preparo o pacote; responder é das pessoas.

## Resultado: passou

226 textos das 240 sessões novas, de 120 artigos que nenhuma rodada tinha usado.

| critério | limite | resultado |
|---|---|---|
| 1. pergunta errada em texto sem troca | 1% | nenhuma pergunta em 226 textos |
| 2. duas pessoas trocadas entre si | 60% e +20 pontos | 38 → 95 de 155: 25% → 61% |
| 3. órgãos e lugares | não menos | 5 → 5 de 19; 30 → 30 de 51 |
| 4. outro alerta, ou texto que muda de resultado | 0 | 0 |
| 5. tempo do `compare` | +5% | +0,4% e +3,1%, em tempo de processador, nas duas ordens |

O critério 2 passou por um ponto. O 1 passou com folga, e era o que tinha derrubado as duas tentativas anteriores.

## O que isso não prova

- As trocas são plantadas por programa. Quantas um modelo comete sozinho, isto não mede.
- Quem lê as perguntas é quem escreveu a regra.

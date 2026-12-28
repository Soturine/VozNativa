# Plano da v0.73: a palavra trocada pela oposta

Aberta em 28/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de escrever a regra.

## O defeito

O `compare` confere se a reescrita diz o mesmo que o original. Troquei uma palavra pela oposta em 42 frases, nos dois sentidos. Em **41 das 84** trocas ele não disse nada:

- "votou a favor da obra" → "votou contra a obra";
- "o réu culpado" → "o réu inocente";
- "a peça foi mal recebida" → "bem recebida";
- "o documento é verdadeiro" → "é falso".

Ele já conhece alguns pares, como "aumentou" e "diminuiu", e os trata como falha. Falta o resto.

## O que muda

Uma lista de pares opostos e uma regra: numa frase que o `compare` já emparelhou com a do original, se uma palavra do par sumiu e a outra apareceu **no mesmo lugar**, ele pergunta se o sentido virou. É pergunta (`review_required`), não falha.

A regra se cala quando a reescrita diz o mesmo:

- com negação de um lado só: "não é fácil" → "é difícil";
- com duas trocas que se anulam: "mais caro" → "menos barato";
- quando os lados trocam junto: "Ana chegou antes de Rui" → "Rui chegou depois de Ana".

## Desenvolvimento e conferência

Uso textos que sessões reais entregaram nas rodadas anteriores, com o original de cada um.

| Parte | Rodadas | Pares |
|---|---|---|
| Desenvolvimento | v0.47 a v0.54 | 4.799 |
| Conferência | v0.56 a v0.63 | 2.060, de 792 originais |

Os da conferência já serviram para outras regras. Para esta, só os contei: não os leio nem rodo a regra neles antes de o código estar num commit.

Em cada texto da conferência troco uma palavra da lista pela oposta, sorteada, e vejo se o aviso aparece. **Mudança feita em 28/12, antes de abrir a conferência:** a palavra trocada tem de existir no original. No desenvolvimento, quatro em cada dez trocas caladas eram de palavras que só a reescrita trazia, e aí nada no original diz o contrário.

### Critérios

1. Pergunta nova em reescrita que diz o mesmo: no máximo **10 textos** dos 2.060 (0,5%). Leio todas.
2. Texto que passa a **falhar** por causa da regra: zero.
3. Das trocas plantadas, pelo menos **85%** apontadas, por esta regra ou por outra que já existia.
4. Tempo do `compare`: no máximo **5%** a mais que na v0.72, na mediana de seis medidas, três em cada ordem.
5. A suíte inteira passa, e nenhum aviso da v0.72 some.

Se o critério 1 ou o 3 falhar, corrijo a causa e há uma segunda tentativa, com textos novos. Se falhar de novo, a regra sai.

## A conferência

Feita em 28/12, com o código do commit `0e12ef1`: 2.059 pares.

| Critério | Limite | Resultado |
|---|---|---|
| 1. Pergunta nova em reescrita que diz o mesmo | 10 textos | **2 textos**, as duas perguntas erradas |
| 2. Texto que passa a falhar | 0 | **0** |
| 3. Trocas plantadas apontadas | 85% | **1.434 de 1.609, ou 89,1%** (a v0.72 aponta 493, ou 30,6%) |
| 5. Avisos da v0.72 que somem | 0 | **0**; em 3 textos a mensagem de um aviso mudou, por outra causa |

**Os 3 textos.** O aviso sobre "5 dias" alternava entre duas mensagens, com o mesmo código e a mesma gravidade. A v0.72 sozinha também alterna, de uma execução para outra: o `compare` apagava os trechos em outra língua na ordem de um conjunto do Python, que muda a cada execução. Quando uma data em inglês ficava dentro de um trecho em inglês, a ordem decidia a resposta. Agora o trecho mais longo sai primeiro. Em 2.559 pares lidos três vezes, com ordens diferentes, esses eram os únicos três que mudavam.

**Correções depois da conferência.** Uma das duas perguntas erradas vinha de um erro de digitação, um "i" colado antes do verbo, lido como negação. O "i" só nega antes de "l", "m" e "n" ("ilegal", "imoral"). E "é mais caro" → "é menos barato" ainda recebia pergunta no fim da frase, embora o plano dissesse que não: a segunda troca só contava quando as palavras vizinhas batiam. Repeti os mesmos 2.059 pares com as duas correções: 1 pergunta errada em vez de 2, e as mesmas 1.434 trocas apontadas. Isso não é medida nova, porque os textos já eram conhecidos.

**Critério 4.** De 3% a 4,4% a mais: 3% entre as duas versões, e 4,4% com a regra ligada e desligada no mesmo programa. O limite era 5%.

**Critério 5.** A suíte inteira passa.

## O que isso não prova

- Só os pares da lista são vistos. A troca plantada usa a mesma lista: mede se a regra acha o lugar, não se a lista basta.
- Os textos são quase todos notícias.
- Oposto dito com outras palavras ("ganhou" → "voltou de mãos vazias") continua invisível.

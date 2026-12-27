# Auditoria da v0.56

Três defeitos que apareceram em uso real, e que o programa ou a Skill causavam.

## O que muda para quem usa

**A resposta não nega mais o que foi feito.** A Skill rodava a comparação e, no fim, dizia "não comparei com o original pelo programa". A frase vinha pronta na própria Skill. Agora ela manda comparar antes de responder, e a frase saiu.

**Original que cita outra língua.** Um texto em português com falas em inglês ou espanhol fazia o `compare` reprovar resumos certos: a data "August 5, 2024" virava "5 de agosto de 2024", e para ele a data era inventada. Agora ele lê datas, valores, nomes e negações desses trechos. O valor traduzido vira pergunta, não falha. E a página avisa que do resto da tradução quem cuida é você.

**Lista numerada.** O "1." de um resumo em tópicos deixou de contar como número inventado.

**PDF.** Uma linha com duas fontes do mesmo tamanho não parte mais o parágrafo, e "fi" não sai mais com os bytes trocados.

## Resultado

Duas conferências. A primeira reprovou em três critérios, e a leitura mostrou as causas: nome de país traduzido, negação solta, lista numerada, e um aviso que convidava a desistir. A segunda usou textos novos e passou em todos ([PLAN](PLAN.md#segunda-conferência-passou)).

| 280 tarefas iguais, com cada Skill | 0.55 | 0.56 |
|---|---|---|
| rodou a comparação e negou | 26 de 268 | **0 de 274** |
| contou que comparou | 240 de 268 | **271 de 274** |
| texto entregue reprovado | 49 de 258 | 40 de 256 |
| resumo de ensaio reprovado, lido pelas duas versões | 112 de 385 | **68** |

## Limites

- Só inglês e espanhol são lidos. Em outra língua, a página avisa e mais nada.
- Ninguém confere a tradução em si.
- Um único modelo, pequeno, escreveu todas as sessões, e quem leu os textos liberados foi quem escreveu a regra.
- Em 6 das 280 tarefas a Skill não rodou a comparação.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

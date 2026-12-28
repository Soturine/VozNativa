# Auditoria da v0.74

Das 112 frases com descuidos do dia a dia que escrevi, a v0.73 se calava em 60. O mais comum nos textos reais é a crase que falta antes de um nome no singular. Em trechos já lidos, "quanto a história do bairro" aparece uma vez para cada três "quanto à história do bairro".

## O que muda para quem usa

O `diagnose` passa a sugerir:

| no texto | sugestão |
|---|---|
| Quanto **a** história do bairro, falta contar o começo. | à |
| Os dois pertencem **a** mesma turma. | à |
| Fomos **a** praia no domingo. | à |
| A vila fica **há** 20 km da capital. | a |
| Ele não veio, e **tão pouco** avisou. | tampouco |
| O prêmio foi **entregado** ontem. | entregue |

Nada muda sozinho.

Antes de um nome no singular, a crase nem sempre cabe: "direito a educação de qualidade" está certo. O programa só avisa quando a frase diz qual é a coisa ("a história **do bairro**", "a **mesma** turma"). Em "devido a chuva forte" ele se cala.

## Resultado

Em páginas que ninguém tinha lido para estas regras:

| | Errados | |
|---|---|---|
| "quanto a história do…" | 4 de 100 | 4% |
| "foi entregado", "foi elegido" | 2 de 44 | 5% |
| "e tão pouco avisou" | 1 de 17 | 6% |
| "fica há 20 km" | 0 de 16 | 0% |

De 4.656 formas oferecidas e aplicadas, o `compare` só reprovou 2, dentro de citação, onde nada deve mudar.

## Limites

- O programa vê uma parte pequena das crases que faltam: 29 de 150 plantadas. Nas outras a frase não diz qual é a coisa, e ele prefere não avisar.
- De "tão pouco" ele vê 18 de 34.
- Quem leu os achados foi quem escreveu as regras.
- Os textos são da Wikipédia. Redação de escola e e-mail não foram medidos.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

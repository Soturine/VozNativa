# Plano congelado da v0.39, frente C9: reescrita fiel que o `compare` reprova

Fixado em 25/12/2026, antes de escrever a mudança e antes de sortear os textos da conferência.

## O problema, medido

As 240 reescritas da frente C3 (Wikipédia e Wikivoyage, modelo pequeno, "mantenha todo o conteúdo") foram feitas para contar alertas novos. Elas mostraram outra coisa: o `compare` **reprova 97 das 240 (40%)**. Li as 97. Em cerca de quatro de cada cinco, nada mudou de sentido. No produto a reprovação é final: o motor descarta o texto e nem o juiz a reverte. Então isto não é excesso de zelo, é texto bom jogado fora.

As causas são poucas:

| Causa | Exemplo |
|---|---|
| o mesmo valor em outra grafia | "1 de abril" e "1º de abril"; "3°" e "3.º"; "12 500" e "12.500"; "anos 80" e "anos 1980"; "5:45h" e "5h45"; "3 de agosto e 4 de agosto" e "3 e 4 de agosto" |
| palavra lida como o que não é | "na Segunda Guerra" e "na sexta posição" como dia da semana; "a prova dos 100 metros" como marca de certeza; "um segundo turno" como duração |
| valor que continua no texto, citado menos vezes | "nasceu em 1896… nasceu no Canadá em 1896" dito uma vez só |
| nome com outra grafia ou outra forma | "Nova Iorque" e "Nova York"; "da Irlanda" e "irlandesas"; "Randoph" e "Randolph" |
| negação dita de outro jeito | "foi incapaz de" e "não conseguiu" |
| termo curto sem as aspas, ou com outras | "«rodinhas»" e "rodinhas" |

## A hipótese

Reprovar exige prova de que o valor **sumiu ou mudou**. Quando o próprio texto mostra que ele continua lá:

- **mesma grafia normalizada:** sem alerta;
- **continua lá, mas com menos menções, outra forma ou outra leitura:** pergunta (`major`), que o juiz ou a pessoa responde. **Nunca silêncio.**

Nenhum tipo de alerta deixa de existir, e nenhum critério de reprovação muda quando não há essa evidência.

## Conjuntos

- **Desenvolvimento:** as 240 reescritas já lidas, os 2.500 casos de troca da C3 e os 1.121 de `v039_invariants.py`.
- **Conferência:** 200 reescritas novas, de páginas que os dois sorteios anteriores não usaram, tiradas de outra parte da Wikipédia (`pages-articles6`, segunda parte) e do Wikivoyage; 100 com alguma das formas e 100 sem escolha. Mesmo modelo, mesmo pedido.

**Leitura antes da medida.** Para cada reescrita que o código congelado (`537fa8d`) reprova, leio o original e a reescrita e registro: fiel, mudou o sentido, ou dúvida. O registro vai para o repositório antes de eu rodar o código novo nelas.

## Critérios

1. **Reescritas fiéis reprovadas:** caem pela metade ou mais.
2. **Reescritas que mudaram o sentido:** nenhuma passa a sair sem alerta. As que descem de reprovada para pergunta são publicadas uma a uma e ficam em até 20% delas.
3. **Trocas e perdas colocadas de propósito** (os casos da C3 e os invariantes): nenhuma deixa de ser apontada, e até 2% descem de reprovada para pergunta.
4. **R9 e suítes semânticas:** nenhuma linha perdida, nenhum caso a menos.
5. **Citação entre parágrafos (C1):** a conferência dela é feita com o código da C1; no fim, o código final repete a medida e nada pode piorar.

Falhou um, a mudança sai. No máximo duas tentativas, a segunda com textos novos.

## Primeira tentativa: não passou

Código novo `5265673`, congelado `060569e` (o `537fa8d` com a correção de uma quebra que o R9 achou). Foram 200 reescritas novas, e o congelado reprova 61. Li as 61 antes de rodar o novo: **47 fiéis, 10 com o sentido mudado, 4 em dúvida** (`evals/v039/FAITHFUL_LABELS.json`).

| Critério | Resultado |
|---|---|
| 1. fiéis reprovadas caem pela metade | **falhou:** 47 → 29 (38% a menos) |
| 2. mudou o sentido: nenhuma sai sem alerta, até 20% descem para pergunta | passou: 0 sem alerta, 1 de 10 desceu ("passaram de um ano" → "passaram de ano") |
| 3. trocas plantadas: nenhuma some, até 2% descem | passou: 17 de 3.476 desceram (0,5%) |

A única que ficou sem alerta tem a mesma data escrita de outro jeito ("1 de julho", "1.º de julho").

## Segunda tentativa, fixada antes de escrever o código

O que sobrou mostra as mesmas causas em formas que a primeira não cobria. Mudam:

- **mesma grafia:** o ano abreviado ("2017–18", "1891–2"), a segunda década de uma lista ("anos 40 aos 60"), o ponto final dentro das aspas;
- **continua no texto:** o ordinal por extenso ("1.ª etapa" e "primeira etapa"), a data que retoma o ano ("novembro do mesmo ano"), "os dois" que retoma quem já foi citado, "duas vezes" e "dois adiamentos", o valor que estava dentro das aspas retiradas;
- **nomes:** o adjetivo pátrio nos dois sentidos ("Peru" e "peruana", "Holandês" e "Holanda"), o plural em minúscula, a consoante muda ("Actor" e "Ator"), a palavra traduzida de um nome de instituição ("University" e "Universidade");
- **marcadores:** a conta passa a ser feita em **cada** par de frases que mudou, e não só no primeiro. É mais exigente. As listas de expressões próximas ganham as contrações ("resulta da") e as formas que faltavam.

**Textos:** 200 reescritas de páginas que nenhum sorteio usou, tiradas de `pages-articles4` e do Wikivoyage, com o mesmo modelo, o mesmo pedido e a mesma leitura antes da medida. Os critérios são os mesmos cinco. Se falhar, a mudança sai, menos os defeitos de leitura que têm teste próprio ("em 2019, mil pessoas" e a quebra na data cortada pela linha).

## Segunda tentativa: também não passou. A mudança saiu

Código `deadd4c`, com 200 reescritas novas. O congelado reprova 72, que li antes de rodar o novo: **65 fiéis, 5 com o sentido mudado, 2 em dúvida** (`evals/v039/FAITHFUL_LABELS_2.json`).

| Critério | Resultado |
|---|---|
| 1. fiéis reprovadas caem pela metade | **falhou:** 65 → 44 (32% a menos) |
| 2. mudou o sentido: nenhuma sai sem alerta, até 20% descem para pergunta | no limite: 0 sem alerta, 1 de 5 desceu (os dois nomes de uma marinha trocaram de lugar) |
| 3. trocas plantadas: nenhuma some, até 2% descem | passou: 5 de 1.001 |

O código do `compare` voltou ao `060569e`. Ficaram os dois defeitos de leitura com teste próprio: a data cortada pela linha e "em 2019, mil pessoas", cujo "mil" não era lido, de modo que trocá-lo passava em silêncio (`evals/test_v039_scale_after_a_number.py`).

### O que isso ensina

As causas não são poucas, como a hipótese dizia. Cada sorteio traz formas novas: "posição 166" e "166ª posição", "Benim" e "Benin", "EUA" e "Estados Unidos", "três" anunciando uma lista de três. Resolver por lista rende um terço, e a lista seguinte renderá menos. O caminho que resta é outro: **quem julga a equivalência é o juiz, e não uma regra.** Hoje a reprovação não chega a ele. Mudar isso é decisão de produto, porque troca segurança por aproveitamento, e não cabe nesta rodada.

### Decisão que cabe ao mantenedor (D2)

Adotar o código de `deadd4c` mesmo assim. **A favor:** em texto novo salva 21 de 65 reescritas fiéis (e 18 de 47 no primeiro sorteio), não silenciou nenhuma mudança de sentido e nenhuma troca plantada, e a suíte passava inteira. **Contra:** falhou o critério fixado antes, duas vezes, e acrescenta um módulo e três listas para manter.

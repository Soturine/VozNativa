# Auditoria da v0.33

A rodada tinha um alvo: que o PROOFREAD não passe ao singular um plural certo de "fazer" ou "haver". **A mudança cumpriu todos os critérios e entra na versão.**

O [plano](PLAN.md) e o instrumento foram fixados antes da correção (`11428c8`), a correção antes de abrir as fontes (`928df4c`), e a leitura foi registrada antes de rodar o código novo nelas (`9808aa0`, [rótulos](../../../evals/v033/LABELS.json)). A evidência bruta fica em `../v012-integral-evidence/v033-*`, com selo de hashes.

## O defeito e a correção (`928df4c`)

Com o registro formal declarado, "os deputados **fizeram** um minuto de silêncio" virava "fez um minuto", e "tudo o que **houveram** dos moradores" virava "houve". Sem registro declarado, a troca era só sugerida.

1. **"Fazer"** só é corrigido sozinho com sinal de tempo decorrido ("fazem dois anos que saiu") ou quando a frase é só isso ("Fazem seis meses."). Com sinal de que alguém fez, nada é apontado. No resto, é sugestão.
2. **"Haver"** não é apontado como auxiliar ("hajam concluído"), no voto ("bem hajam") nem diante de um singular ("houveram vista da ilha").
3. **Perto de grafia antiga** ("elle", "annos", "quaes", "mui"), "haver" é sugerido e nunca corrigido sozinho, porque ali pode querer dizer obter ou ter.

As duas primeiras partes são a segunda tentativa da [v0.32](../v0.32/AUDIT.md), reprovada em texto antigo. A terceira é nova.

## Conferência

Uma vez, código congelado contra o novo, registro formal declarado, cada fonte por si. Foram lidas 354 correções automáticas do código congelado.

| Fonte | O que é | Lidas | Estragam plural certo |
|---|---|---|---|
| texto atual | 395.881 artigos da Wikipédia, três partes nunca abertas para estes verbos | 250 (o teto) | 12 |
| texto antigo | 642 livros em português do Project Gutenberg, 20,6 milhões de palavras | 104 | 67 |

| Critério | Limite | Resultado |
|---|---|---|
| 1. texto atual, plurais certos poupados | 85% | **12 de 12** |
| 2. texto atual, deslizes ainda corrigidos | 95% | **233 de 238 (97,9%)** |
| 3. texto atual, correções que ainda estragam | até 3% | **0 de 233** |
| 4. texto antigo, plurais certos poupados | 85% | **66 de 67 (98,5%)** |
| 5. texto antigo, deslizes ainda apontados | 85% | **32 de 37 (86,5%)** |
| 6. correções que ainda estragam, na soma | até 8% | **1 de 236 (0,4%)** |
| 7. correções ou avisos novos, nos 605 casos coletados | nenhum | **nenhum** |
| 8. dez conjuntos já lidos | nenhum tipo cai; R9 sem perda | cumprido (R9: 4.691 linhas, nenhuma perdida) |

**O critério 5 passou no limite:** mais um deslize sem aviso e a mudança teria saído.

O único plural certo que ainda é trocado é "os Toscanos houveram os metros hendecasyllabos", de um livro do século XIX (Almeida Garrett): a única grafia antiga por perto está numa palavra que a lista não cobre, com "y".

## O custo aceito

- **Texto antigo:** dos 37 deslizes que o código anterior corrigia, 2 continuam corrigidos, 30 viram sugestão e 5 deixam de ser apontados ("entre os quaes houveram cem officiaes mortos").
- **Texto atual:** dos 238, 2 viram sugestão e 3 deixam de ser apontados. Um deles é um deslize com singular ("houveram alteração"), custo já previsto na v0.32.
- **Uma palavra estrangeira perto do verbo** pode ser lida como grafia antiga. O efeito é uma sugestão no lugar da correção.

## Leitura

Na dúvida, contou como deslize. Foram três casos nos livros: "de que houveram dous filhos", "do casamento houveram os seguintes filhos" e "hajam vista o Pavilhão negro".

## Registrado, sem correção

| Padrão | Nota |
|---|---|
| texto antigo em edição de grafia atualizada | não há sinal; "haver" continua corrigido sozinho com registro formal |
| palavra repetida que é do texto | aguarda a [decisão do mantenedor](../v0.31/AUDIT.md#decisão-que-cabe-ao-mantenedor) |
| `compare` na citação entre parágrafos | reprovado duas vezes na v0.28 |
| trecho estrangeiro no meio de uma frase em português, sem aspas | só aparece com erro injetado |

## O que esta rodada não prova

Nenhum conjunto daqui é o holdout independente. Quem leu e rotulou as correções foi o agente que escreveu o código. O texto atual vem todo da Wikipédia. Não houve revisão humana, e a 1.0 continua dependendo de H1 e H2.

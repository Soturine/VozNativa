# Auditoria da v0.64

Reli trabalhos acadêmicos de um piloto privado com o programa. O que ele apontava estava quase todo certo, mas oito descuidos comuns passavam sem aviso. As frases desta página e dos testes são inventadas, em outros assuntos.

## O que muda para quem usa

O `diagnose` passa a sugerir:

| no texto | sugestão |
|---|---|
| A ponte fechou e **ainda sim** o ônibus passou. | ainda assim |
| A festa existe **a** séculos na cidade. | há |
| Graças **as** doações, a escola reabriu. | às |
| Os alunos **tem** aula hoje. | têm |
| O dono **da empresas** viajou. | uma das duas palavras está fora de número |
| **Destaca-se** as obras do porto. | Destacam-se |
| Foi **realizado** a contagem dos votos. | realizada |
| A soma **de das** duas ruas. | das |

Nada muda sozinho: são sugestões, e quem escreve decide. Em texto literário, a forma fica como está.

Duas outras mudanças:

- Dentro de uma citação, a sugestão avisa que o trecho fica como foi citado, a não ser que alguém decida mudar.
- Num texto que começa por marcador de lista ("* Aplica-se os valores"), o `compare` tomava a primeira palavra por nome. Não toma mais.

## Resultado

Li 481 achados em páginas da Wikipédia que nenhuma rodada tinha lido para estas regras: **464 certos** ([PLAN](PLAN.md#resultado-da-segunda-tentativa-passou)). Nenhum tipo passa de 7,5% de erro.

É a segunda tentativa. Na primeira, dois tipos erraram 13%: "a" que não é "há" ("dados relativos a anos anteriores") e "o artigo deve ser proposto a eliminação", em que falta só a crase.

O `diagnose` ficou 19% mais rápido e o `compare`, de 11% a 13%.

## Limites

- **`plural_accent` vê pouco: 30 de 150 descuidos postos de propósito.** Só acusa quando o sujeito está colado ao verbo. Em "as pessoas do bairro que tem", ele cala.
- Os outros sete tipos veem entre 23 de 32 e todos os que pus, mas pus nos mesmos padrões das regras. Num texto real o alcance é menor.
- Trecho em espanhol e palavra digitada pela metade ("base de dos" por "dados") ainda geram aviso errado.
- Quem leu os achados foi quem escreveu as regras.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

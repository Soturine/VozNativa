# Auditoria da v0.85

## O que muda para quem usa

- **Texto longo:** comparar um livro de 98 mil palavras leva 85 segundos (antes, passava de 12 minutos). Uma letra grega, um "µ" ou um "ı" no texto não atrasa mais a comparação.
- **Partida:** um `compare` curto cai de 590 para 422 milissegundos (mediana de onze, na mesma máquina).
- **Arquivo estranho não trava:** 100 mil linhas em branco, ou uma "palavra" de 200 mil letras, passavam de 100 segundos em vários comandos. Agora o pior caso leva uns 20.
- **Número com mais de 4.300 algarismos** entra na comparação, em vez de dar erro em inglês.

**Nenhum relatório mudou,** salvo o desse número gigante, que antes não existia. A [conferência](PLAN.md#resultado-passou) comparou byte a byte.

## O que muda para quem mexe no código

As regras de gramática estavam numa função com 286 caminhos. Agora cada família tem a sua, numa lista: para pôr uma regra nova, escreva a função e acrescente à lista.

## O que as ferramentas apontaram

**Derivanta** (605 candidatos):

| Achado | Decisão |
|---|---|
| função com 286 caminhos | aceito: dividida; a soma de caminhos do pacote cai de 9.955 para 9.874 |
| `seen` copiada em cinco módulos, duas constantes sem uso | aceito |
| funções grandes no `compare`, `planner` e nos módulos de vocabulário | adiado: funcionam, têm teste, e dividir por dividir não ajuda ninguém |
| listas de palavras parecidas em módulos diferentes | recusado: cada regra precisa da sua, e juntar mudaria os relatórios |

A contagem dele subiu de 605 para 607, porque uma função enorme virou várias médias.

**Assertiva:** nenhum achado novo em relação à [v0.82](../v0.82/AUDIT.md).

## Limites

- Um livro ainda leva mais de um minuto. Por capítulo é bem mais rápido: 5 mil palavras levam uns 2 segundos.
- Uma linha com 60 mil pontos seguidos ainda demora mais de 14 segundos no `plan`.
- As medidas são de uma máquina só, com Windows.

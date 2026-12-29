# Auditoria da v0.100

## O que muda

Cada aviso do `diagnose` diz agora **quanto o seu tipo já errou**. O campo `trust` tem três valores:

| `trust` | Quando | O que fazer |
|---|---|---|
| `firm` | lido 10 vezes ou mais, com no máximo 8% de erro | pode ser passado à pessoa |
| `check` | lido 10 vezes ou mais, com mais erro que isso | ler a frase antes |
| `unmeasured` | lido menos de 10 vezes | ler a frase antes |

O campo `record` dá os números: "infra-estrutura" vem com 441 lidos e 8 errados, e "circulo" com 233 lidos e 25 errados.

Também mudou:

- formulário que repete a mesma instrução recebe um aviso só, com o lugar das outras repetições;
- palavra dentro de endereço de internet, como "curva+de+uma+substncia", não conta mais como erro de digitação.

## Resultado

Li os 322 avisos de 180 artigos científicos novos, em ordem sorteada, sem ver o tipo nem o `trust`.

| | Avisos falsos |
|---|---:|
| `firm` | 3 de 194 (1,5%) |
| todos os outros | 11 de 128 (8,6%) |

Os `firm` são 60% dos avisos. Sem os cinco artigos com mais avisos, a conta dá 3 em 113 e 11 em 123.

Depois da medida, esta leitura entrou nos números do `record`, que agora somam 2.013 avisos lidos.

## Limites

- **Quem lê é quem escreveu as regras.** Não é revisão independente.
- Quase todos os `firm` são grafia antiga, hífen e erro de digitação. Sem esses três, sobraram 28 avisos, menos que os 30 pedidos no plano. Nenhum era falso, mas o número é pequeno demais para concluir.
- Os números vêm de texto **já revisado**. Num rascunho com muitos descuidos, quase todo aviso está certo.
- Em trecho curto, `trust` não mudou o que o agente fez, em quatro sessões. Em texto longo, isso não foi medido.
- `firm` não quer dizer certo.

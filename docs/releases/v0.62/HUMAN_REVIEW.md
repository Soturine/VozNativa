# Revisão humana cega (H1): pacote com 36 pares

**Estado:** substituído pelas [páginas da v0.110](../v0.110/HUMAN_REVIEW.md). Não envie mais estes arquivos. Nenhuma pessoa respondeu a eles.

Substitui o da [v0.39](../v0.39/HUMAN_REVIEW.md), que tinha 18 pares. Aqui são 36, acima dos 30 que o protocolo pede para dar proporção.

## O que está sendo comparado

O mesmo modelo recebeu o mesmo pedido duas vezes: uma com a Skill instalada, outra sem ela. Quem avalia vê o texto original, o pedido e as duas respostas, sem saber qual é qual. A Skill está do lado A em 18 pares e do lado B em 18.

| Pedido | Pares |
|---|---|
| resumo ou pontos principais | 9 |
| e-mail ou mensagem contando o texto | 9 |
| deixar mais claro ou mais natural | 9 |
| explicar para leigo | 9 |

Os textos são artigos do Global Voices (CC BY 3.0) que nenhuma rodada usou, sorteados sem leitura. Artigos sobre violência ficaram de fora do sorteio.

## O que enviar

| Arquivo, em `../v012-integral-evidence/v062-human/enviar/` | Para quem |
|---|---|
| `revisao-cega.html` | duas pessoas ou mais, de fora do projeto |
| `pedidos-novos.html` (H2) | outra pessoa, também de fora |

São páginas que abrem no navegador, sem instalar nada. No fim, a pessoa baixa um arquivo de respostas e devolve.

**Nunca envie `pairs.json` nem `tasks.json`**, que ficam na pasta de cima: o primeiro diz qual resposta é de quem.

A mensagem para acompanhar as páginas é a da [v0.24](../v0.24/HUMAN_REVIEW.md).

## Como ler as respostas

```
python scripts/human_review_package.py summary --tasks ../v012-integral-evidence/v062-human/pairs.json respostas-1.json respostas-2.json
```

## Limites

- Os 36 pares vêm de um só modelo e de um só tipo de texto, artigo de jornalismo cidadão traduzido.
- Alguns originais trazem trechos em outra língua, como no artigo publicado.
- Proporção com 36 pares ainda tem margem larga. Dá para ver diferença grande, não pequena.

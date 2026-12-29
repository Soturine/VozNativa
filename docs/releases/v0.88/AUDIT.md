# Auditoria da v0.88

## O que muda

O `diagnose` passa a sugerir o acento que faltou quando a palavra também existe sem ele, e mais quatro descuidos de quem escreve com pressa:

| No texto | Sugestão |
|---|---|
| Eu carrego a lista no **inicio** do programa. | início |
| Preciso de um diretório **especifico** para isso. | específico |
| Não **ha** nenhuma diferença entre os dois. | há |
| Instalei o programa e **esta** funcionando. | está |
| O problema **e** que ele não abre. | é |
| Todos os campos **tem** o mesmo nome. | têm |
| Se alguém **poder** me ajudar, agradeço. | puder |

A palavra de antes decide. "Eu inicio o servidor cedo" e "ele referencia o artigo dela" continuam sem aviso. Tudo é sugestão.

## Resultado

- **Em texto novo:** 162 achados certos de 164 lidos.
- **Quanto vê:** 804 de 1.044 descuidos procurados. A v0.87 via 203.
- **Formas oferecidas:** o `compare` não reprova nenhuma das 2.385.
- **Tempo:** o mesmo.

Os textos são do Stack Overflow em português, um fórum de programação, com licença CC BY-SA. É a primeira medida do projeto fora da Wikipédia e da imprensa em textos escritos com pressa. As contagens estão no [plano](PLAN.md#resultado-passou).

## Limites

- **Texto revisado não foi medido com páginas novas.** Em 585 mil parágrafos já conhecidos, quase todos da Wikipédia, as regras acham 5.782 coisas, e parte delas a v0.87 já dizia. Li uma amostra: quase tudo certo, com erro em trechos de outra língua.
- Continuam passando: "e" no lugar de "é" fora de "o problema e que", o plural perdido no adjetivo ("as casas bonita") e seção por sessão.
- Um nome estrangeiro com letra dobrada, como "puppeteer", ainda conta como grafia antiga e cala as sugestões novas perto dele.
- Fui só eu que li.

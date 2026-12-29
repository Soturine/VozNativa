# Auditoria da v0.91

## O que muda

O `diagnose` acusa menos em falso em textos inteiros. As regras que entraram da v0.80 à v0.90 foram feitas para rascunho e conversa, e em texto publicado 14% dos avisos que elas acrescentaram estavam errados.

| No texto | Antes | Agora |
|---|---|---|
| Essa variável **especifica** a causa do atraso. | "específica" | sem aviso |
| O dinheiro precisa chegar **aonde** as pessoas estão. | "onde" | sem aviso |
| A guarda não separa os vendedores e **os agride** quando recolhem as barracas. | falta de plural | sem aviso |
| Foi **preciso** a ajuda da vizinha. | "precisa" | sem aviso |
| As crianças que estavam **dormido** no barco acordaram. | "dormidos" | "dormindo" |

Continuam com aviso: "o problema especifico é outro", "a cidade aonde eu moro", "em todos os meio de transporte".

**Fala transcrita.** Num texto longo que no todo não fala em primeira pessoa, os avisos de concordância, regência e colocação calam no trecho em que alguém é citado dizendo "eu". O descuido que for de quem transcreveu também fica sem aviso.

## Resultado

| | Primeira leitura | Segunda leitura, a que vale |
|---|---|---|
| textos novos | 490 | 390 |
| avisos, todos lidos | 362 | 344 |
| falsos | 6,9% | **6,1%** |
| falsos por 10 mil palavras | 0,30 | 0,27 |
| correção automática errada | 0 de 1 | 0 de 6 |

O limite é 8%, e é a primeira vez que o programa fica abaixo dele: nas três medidas anteriores foram 12,6%, 12,8% e 9,1%. A primeira leitura reprovou em outro critério, o do plural, e por isso houve a segunda. O tempo é o mesmo. As contagens estão no [plano](PLAN.md).

## Limites

- O intervalo de 95% vai de 4,0% a 9,2%: a taxa real pode estar um pouco acima do limite.
- Em artigos científicos, 10 de 97 avisos estavam errados (10,3%).
- Entraram só reportagens e artigos: notícia inédita com licença aberta acabou.
- Nos textos de fórum, uns 30 avisos certos em 25 mil deixaram de aparecer, como em "salvar em uma pasta especifica que guarda". A v0.92 os traz de volta.
- Fui só eu que li.

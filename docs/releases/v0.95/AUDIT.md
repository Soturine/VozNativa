# Auditoria da v0.95

## O que muda

O `diagnose` passa a sugerir a palavra certa quando a errada **tem sinal de descuido**:

| No texto | Sugestão |
|---|---|
| O **tranporte** atrasou. | transporte |
| O **arqiuvo** sumiu. | arquivo |
| A **váriavel** mudou. | variável |
| O resultado foi **ocontrário** do previsto. | o contrário |

Nada disso é corrigido sozinho. Continuam sem aviso termo raro e certo ("patência", "chancelamento"), futuro ("vencerá") e grafia de Portugal ("chegámos").

## Resultado

| Texto novo | Avisos falsos |
|---|---|
| 180 artigos científicos | 1 de 51 |
| 40.000 parágrafos de fórum, 150 avisos lidos | 4 de 150 |

A primeira versão da regra reprovou em artigos: 7 falsos em 44. Ela apontava qualquer palavra parecida com outra. A de agora só fala quando a própria palavra mostra o descuido.

As contagens estão no [plano](PLAN.md#resultado-da-segunda).

## Limites

- **Dos 51 avisos em artigos, 41 vêm de um texto só**, digitalizado com "çáo" no lugar de "ção". Sem ele, é 1 falso em 10.
- Descuido sem sinal passa: "enfretamento" não é apontado, porque nada o separa de "chancelamento", que existe.
- O tempo sobe 4,7%, mais 0,1 s para carregar a lista de palavras.
- Fui só eu que li.

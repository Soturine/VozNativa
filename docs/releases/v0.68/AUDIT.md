# Auditoria da v0.68

Escrevi 132 frases inventadas com palavras trocadas por outras parecidas, conectivos errados e número que não combina. A v0.66 deixava passar 107.

Não existe v0.67: a tentativa de apontar a falta de acento errou mais do que o limite, duas vezes, e fechou sem versão.

## O que muda para quem usa

O `diagnose` passa a sugerir:

| no texto | sugestão |
|---|---|
| Faltou bom **censo** ao diretor. | senso |
| Há risco **eminente** de queda. | iminente |
| Ele **infligiu** a lei. | infringiu |
| O atraso pôs em **cheque** o plano. | xeque |
| **A medida que** chovia, o rio subia. | À medida que |
| Fechou cedo, **haja visto** o frio. | haja vista |
| Ele nem **se quer** ligou. | sequer |
| **Devem** haver outros caminhos. | Deve |
| **Falta** dois parafusos na mesa. | Faltam |
| Comprei **dois pão** na esquina. | dois pães |
| O bilhete veio para **eu**. | mim |
| Já **é** duas horas da tarde. | são |

Nada muda sozinho: são sugestões, e quem escreve decide. Em registro informal, "devem haver", "falta dois" e "dois pão" não entram no plano de revisão como erro: são variantes comuns da fala.

O `compare` lia algumas dessas trocas como mudança de sentido:

- "haja vista que" conta como causa, do mesmo modo que "haja visto que";
- "senão houver verba" é lido como "se não houver";
- "senão me engano" é lido como "se não me engano", também quando a frase já tem outro "não";
- em "AS vezes o que parece", "AS" é o artigo, e não uma sigla;
- "seis ponto" e "seis pontos" são a mesma quantidade.

## Resultado

Na segunda tentativa, li 269 achados dos tipos que ficaram, em páginas que ninguém tinha lido para estas regras: **259 certos** ([PLAN](PLAN.md#resultado-da-segunda-tentativa-seis-tipos-ficam-um-sai)). O pior tipo tem 8% de erro, em 25 achados.

Em 39 deles a v0.66 já avisava, quase sempre sem dizer a forma certa. Agora sai um aviso só, com a forma.

A primeira tentativa reprovou em três tipos. Dois foram corrigidos e passaram. O terceiro, a vírgula entre o sujeito e o verbo ("o dono da padaria, chegou"), errou 11% de novo e **saiu do programa**. "Duzentas gramas" também saiu: não apareceu nos textos, e sem medida não fica.

As formas sugeridas foram aplicadas, uma por vez, em textos de seis coletas. Nas cinco primeiras, o `compare` reprovou nove fora de citação: em sete ele tomou uma correção certa por mudança de sentido, e em duas o achado é que estava errado. Os defeitos foram corrigidos, e a contagem recomeçou a cada vez. Na sexta, de 2.069 formas em textos novos, ele reprovou 50, todas dentro de citação, onde a palavra não deve mudar.

## Limites

- `pronoun_case` ("veio para eu") tem dois casos lidos e `hour_verb` ("já é duas horas") tem um. É quase nada.
- "Falta dois parafusos" foi visto em 10 de 15 descuidos postos de propósito.
- "Em baixo", separado, é a grafia de Portugal. O programa segue a do Brasil e sugere "embaixo".
- Quem leu os achados foi quem escreveu as regras.
- Os textos são da Wikipédia, artigos e páginas de conversa. Redação de escola e e-mail não foram medidos.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.

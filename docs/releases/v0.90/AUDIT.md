# Auditoria da v0.90

## O que muda

O `diagnose` passa a apontar descuidos de quem escreve como fala:

| No texto | Sugestão |
|---|---|
| O erro é referente **a** linha 22 do código. | à |
| Cheguei **a** conclusão de que o erro é meu. | à |
| Você viu que o código **em baixo** não funciona? | embaixo |
| O exemplo **a cima** não abre. | acima |
| Tenho um projeto **aonde** uso esse programa. | onde |
| O programa **as vezes** demora a abrir. | às vezes |
| Vi no registro que **haviam** erros de leitura. | havia |
| Dentro da pasta **existe** outras pastas. | existem |
| Ele copia a lista ao **invez** de usar a original. | invés |

Continuam sem aviso: "quando eu acesso a página", "aonde você vai agora?", "os alunos haviam chegado cedo", "o sinal vem em baixo nível".

**"Em baixo" está certo em Portugal.** A regra nova só avisa quando o texto mostra que é do Brasil, e a antiga se cala quando ele mostra que é de Portugal.

## Resultado

- **Em texto novo:** 298 achados certos de 301 lidos, em fórum e em artigos da Wikipédia. Os três errados foram consertados.
- **Quanto vê:** 761 de 1.036 descuidos procurados. A v0.89 via 372.
- **Em artigos da Wikipédia:** 62 avisos a mais em 135.507 parágrafos.
- **Tempo:** o mesmo.

A primeira versão da regra de "em baixo" reprovou, com pelo menos 9 errados em 53, e foi trocada. As contagens estão no [plano](PLAN.md).

## Limites

- "Em baixo" sem nenhuma marca do Brasil no texto fica sem aviso: 103 dos 143 casos procurados.
- "Aonde" no lugar de "onde" é comum na fala. O aviso segue os manuais.
- Fui só eu que li.

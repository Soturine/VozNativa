# Auditoria da v0.89

## O que muda

O programa já conhecia "nao", "voce", "codigo" e "pagina" sem acento, mas se calava quando havia uma palavra estrangeira por perto. Agora aponta:

| No texto | A forma |
|---|---|
| Fiz um exemplo no jsfiddle, **porem** ele não abriu quando testei. | porém |
| Tenho um site com **varias** divs, e preciso que uma delas não apareça. | várias |
| Preciso explicar o **codigo** quando for fazer a apresentação para uma turma. | código |
| Eu **nao** posso usar isso aqui, mas ela pode. | não |

O aviso só sai quando a frase é claramente portuguesa: três palavras nossas ou mais, e a vizinha também. Em "and **so** on" o programa continua calado.

E três avisos errados deixam de sair: "Eu **digito** o endereço", "quando **digito** o valor" e "o meu **so**", o sistema operacional.

## Resultado

- **No fórum:** das 10.981 palavras sem acento que procurei, aponta 10.105. A v0.88 apontava 9.194.
- **Achados novos lidos:** 113 certos de 116, em fórum e em artigos. Os três errados foram consertados.
- **Em artigos da Wikipédia:** 22 avisos a mais em 68.623 parágrafos.
- **Tempo:** o mesmo.

O método e as contagens estão no [plano](PLAN.md#resultado-passou-depois-de-um-conserto).

## Limites

- Ainda passam 876 das 10.981 palavras. Metade (447) está em frases sem três palavras claramente nossas, 150 junto de aspas ou de código, e 132 depois de palavra com maiúscula, até em casos simples como "Eu **ja** usei".
- O aviso de acento é uma anotação: diz a forma certa na mensagem, mas não a oferece para troca. É assim desde a v0.76.
- Fui só eu que li.

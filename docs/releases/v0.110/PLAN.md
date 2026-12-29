# v0.110: a revisão cega é uma página do site

## O problema

A revisão humana é o que falta para a 1.0. O pacote da v0.62 pedia que a pessoa abrisse um arquivo, lesse 36 pares, baixasse outro arquivo e o devolvesse. É muito para quem não é da área.

## O que muda

- A revisão e os pedidos novos viram páginas do site, com um botão que envia.
- A leitura vai em blocos de 6, com ordem sorteada para cada pessoa.
- As respostas chegam a um formulário do Google do mantenedor, e o resumo lê o arquivo que ele baixa de lá.
- Lados sorteados de novo, sem semente registrada.

## Critérios

1. A página não diz de quem é cada texto, nem traz nome de caso, semente ou nome da ferramenta.
2. Antes do clique em "Enviar", nenhum pedido sai para outro servidor. Depois dele, só para o formulário.
3. O que a pessoa marca é o que o resumo lê, inclusive depois de fechar e abrir a página.
4. Dois envios da mesma pessoa contam uma vez.

## Resultado

Os quatro critérios foram cumpridos. As duas páginas foram usadas num navegador de verdade, do começo ao envio, e o Google confirmou o registro nas duas. Marcações, comentário e recarga da página estão nos testes ou foram conferidos nesse uso.

## O que isso não prova

- Nada sobre a qualidade dos textos: ninguém respondeu.
- Que o Google vá manter essa forma de envio, que não é documentada. Por isso o botão de baixar o arquivo continua.

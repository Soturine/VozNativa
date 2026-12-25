# Segunda tentativa da v0.36 (T5)

Fixada em 25/12/2026, antes de abrir as fontes novas. O [plano](PLAN.md) continua valendo; aqui está só o que muda. É a última tentativa da rodada.

## Por que a primeira falhou

Nos artigos sumiram 20 de 22 falsos (90,9%), e o mínimo era 95%. Os outros cinco critérios passaram: nas conversas sumiram 112 de 122 falsos (91,8%), continuaram 60 de 78 certos (76,9%), e 52 dos 62 mantidos que foram lidos estavam certos (83,9%). Nada mais mudou no diagnóstico, e os conjuntos já lidos ficaram iguais.

Os dois falsos que ficaram nos artigos têm a mesma causa: "é **muito engraçado** para mim ver" e "era **muito arriscado** para mim". A regra tomava toda palavra em -ado e -ido por particípio, como em "a porta foi **destrancada** para mim entrar".

## O que muda na regra

- palavra em -ado ou -ido com medida antes ("muito", "tão", "mais", "bem"…) é avaliação, e o aviso não aparece;
- entram avaliações que faltavam: "engraçado", "arriscado", "delicado", "pesado", "sofrido", "adequado", "apropriado", "questão", "problema", "tanto faz", "importância", "significa muito" e "tornou-se";
- "pelo menos para mim" e o que vem depois de um emoticon contam como começo de oração.

Os 222 avisos lidos na primeira conferência passam a ser desenvolvimento. Neles e nos 192 da v0.34, somem 58 de 58 falsos nos artigos e 242 de 248 nas conversas, e continuam 79 de 108 certos. A regra foi ajustada nesses casos: esses números não provam nada.

## Fontes

Também da Wikipédia de 01/12/2026, e ninguém as abriu para este aviso:

- **artigos:** páginas 1.629.225 a 2.880.804 e 5.024.909 a 8.032.091;
- **conversa:** páginas de discussão 4.946.064 a 8.031.690.

## Critérios

Os seis do plano, com os mesmos números e a mesma leitura: código congelado (o da `0.35.0rc1`) contra o novo, lista misturada, rótulos registrados antes de qualquer contagem e, na dúvida, aviso certo. Falhou um, a mudança sai e a rodada fecha só com o registro.

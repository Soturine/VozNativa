# Auditoria da v0.92

## O que muda

O `diagnose` passa a apontar a concordância que se perde no resto da frase:

| No texto | Sugestão |
|---|---|
| As casas **bonita** ficam na rua de cima. | bonitas |
| As crianças ficaram **feliz** com o presente. | felizes |
| A reunião foi **adiado** para sexta. | adiada |
| Ela ficou **cansado** depois da aula. | cansada |
| Os **professor** chegaram cedo. | professores |
| Perdi as duas **chave** da garagem. | chaves |
| Isso **e** importante para nós. | é |

Continuam sem aviso: "isso torna a vida das pessoas mais fácil", "os setores público e privado", "a princípio foi decidido", "a gente foi convidado", "os dois lado a lado".

Também voltam os avisos certos que a v0.91 tinha calado, como em "salvar em uma pasta especifica que guarda", e "Eu ja usei" recebe aviso perto de palavra estrangeira.

## Resultado

- **Quanto vê:** 1.583 de 2.000 descuidos plantados em frases novas da Wikipédia. A v0.91 via 555.
- **Em texto de gente:** 145 achados certos de 150 lidos, em fórum. As causas de quatro dos cinco errados foram corrigidas.
- **Avisos perdidos:** nenhum, em 25.631 da v0.91.
- **Tempo:** 4% a mais.

As contagens estão no [plano](PLAN.md).

## Limites

- O adjetivo depois do nome é o caso mais difícil: 102 de 400. Em "a foto das manifestações publicada", ele é de outro nome, e o programa cala na dúvida.
- "Este pergunta foi feita" recebe o aviso no lugar errado.
- Descuido plantado é mais regular que descuido de gente.
- Fui só eu que li.

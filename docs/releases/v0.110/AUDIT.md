# Auditoria da v0.110

## O que muda

- **A revisão cega é uma [página do site](https://soturine.github.io/VozNativa/revisao/).** A pessoa lê um texto e duas respostas, marca qual prefere e clica em "Enviar". São 6 textos por vez, com perguntas para quem não é da área, e dá para parar e continuar.
- **Os pedidos novos também têm [página](https://soturine.github.io/VozNativa/pedidos/)**, com o mesmo envio.
- **As respostas chegam a um formulário do Google do mantenedor.** `scripts/human_review_package.py summary` lê o arquivo baixado de lá, conta uma vez cada pessoa e separa quem foi convidado.
- **Os lados foram sorteados de novo.** A semente do pacote anterior está no código público e permitiria descobrir qual resposta é de quem. Ninguém tinha respondido.

## Resultado

As duas páginas foram usadas num navegador de verdade até o envio, e o Google confirmou o registro. Antes do clique, nenhum pedido saiu para outro servidor. Como convidar e como ler: [HUMAN_REVIEW.md](HUMAN_REVIEW.md).

## Limites

- Ninguém respondeu ainda. H1 e H2 continuam `BLOCKED (pessoas)`, e a 1.0 depende deles.
- Essa forma de envio não é documentada pelo Google e pode mudar. O botão de baixar o arquivo continua.
- O programa e a Skill não mudaram.

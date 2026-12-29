# Revisão humana cega (H1) e pedidos novos (H2): duas páginas do site

**Estado:** `BLOCKED (pessoas)`. As páginas estão prontas. Ninguém respondeu ainda, e o agente não responde.

| Página | Para quem | O que a pessoa faz |
|---|---|---|
| <https://soturine.github.io/VozNativa/revisao/> (H1) | cinco ou seis pessoas de fora do projeto | lê um texto e duas respostas, e marca qual prefere; 6 textos por vez |
| <https://soturine.github.io/VozNativa/pedidos/> (H2) | outra pessoa, também de fora | escreve pedidos de revisão com textos inventados |

Não é preciso instalar nada, ter conta nem dar o nome. As marcações ficam no aparelho até a pessoa clicar em "Enviar"; aí vão para um formulário do Google do mantenedor. Se o envio falhar, dá para baixar um arquivo e mandar.

## Como convidar

Ponha um código por pessoa no fim do endereço: `…/revisao/?c=ana1`, `…/revisao/?c=bia2`. A página é pública, e o código separa quem foi convidado de quem só achou o link.

> Oi! Estou avaliando uma ferramenta que mexe em textos e preciso da opinião de gente, não de máquina. Neste link você lê um texto e duas respostas, e marca qual prefere. Não existe resposta certa. São 6 textos por vez, uns 20 minutos, e dá para parar e continuar depois. No fim, clique em "Enviar respostas". Só peço que não converse sobre as respostas com quem também foi convidado.

São 36 pares. Com 6 por pessoa, seis pessoas dão em média uma leitura por par, e a ordem sorteada deixa alguns pares sem leitura. A conclusão pede 30 pares lidos e duas pessoas, então quem quiser ler mais de um bloco ajuda bastante.

## Como ler as respostas

No formulário, em **Respostas**, use o menu de três pontos e **Fazer download das respostas (.csv)**. O programa lê o .csv ou o .zip:

```bash
python scripts/human_review_package.py summary --tasks ../v012-integral-evidence/v0110-human/pairs.json respostas.zip --invites ana1,bia2
python scripts/human_review_package.py holdout respostas.zip --out live_tasks.json
```

Vale o último envio de cada pessoa. Linha que não veio da página fica fora e é contada em `left_out_rows`.

## O gabarito

- `pairs.json` diz qual resposta é de quem. Ele **nunca** vai para o repositório, para o site nem para quem responde.
- Os lados foram sorteados de novo nesta versão, 18 de cada lado, sem registrar a semente. A do pacote da [v0.62](../v0.62/HUMAN_REVIEW.md) está no código público e permitiria refazer o sorteio. Ninguém tinha respondido àquele pacote, e ele não deve mais ser enviado.
- As perguntas foram reescritas para quem não é da área. Medem as mesmas três coisas do [protocolo](../v0.14/C2_HUMAN_REVIEW.md): sentido, naturalidade e escolha.

## Limites

- As respostas não são assinadas. O código de convite reduz a mistura, mas não prova quem respondeu.
- Os 36 pares vêm de um só modelo e de um só tipo de texto: artigos do Global Voices (CC BY 3.0), com o crédito em cada par.
- O pedido de cada par fica visível, e as duas respostas são de programa. Quem lê sabe disso, mas não sabe qual é qual.

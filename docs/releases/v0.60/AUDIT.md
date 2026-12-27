# Auditoria da v0.60

**Encerrada sem versão.** O produto continua na `0.59.0rc1`.

A rodada tentou uma pergunta nova: "no original, o prefeito não é Davi Moura, e sim Rui Prado". Ela aparece quando duas pessoas do mesmo original trocam de lugar no resumo.

## O que se aprendeu

- **O defeito é real e grande.** De 505 trocas de pessoas plantadas em resumos, a versão atual diz alguma coisa em 156. Com a regra, seriam 341.
- **A regra ainda erra demais.** Em sessões novas, 4 de 188 textos certos receberam uma pergunta errada (2,1%), e o limite era 1%. Na primeira conferência ela já tinha ficado 2 pontos abaixo de outro critério.
- As causas estão listadas no [PLAN](PLAN.md#segunda-conferência-reprovou-no-critério-1-e-a-regra-saiu). A regra pode voltar com elas corrigidas, em textos novos.

Os scripts da medida ficam em `scripts/experiments/v060_names.py` e `v060_draw.py`. O código da regra está no histórico, em `voznativa/whose.py` do commit `8e2832f`.

## Limite que a pessoa deve conhecer

Num resumo, **duas pessoas trocadas entre si passam sem aviso em dois de cada três casos**. Confira os nomes e os cargos lendo.

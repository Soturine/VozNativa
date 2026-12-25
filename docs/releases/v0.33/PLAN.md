# Plano congelado da v0.33 (T2)

Fixado em 25/12/2026, antes de qualquer correção no repositório e antes de abrir as fontes da conferência. O commit deste plano é o **código congelado**; em `voznativa/` ele é o da `0.29.0rc1`.

## O problema

É o da [v0.32](../v0.32/PLAN.md): com o registro formal declarado, o PROOFREAD troca sozinho o plural certo de "fazer" e "haver" pelo singular. Nas páginas lidas, 141 de 624 correções estragam texto certo.

A segunda tentativa da v0.32 foi reprovada na soma das fontes. Separadas, elas dizem coisas diferentes:

| Fonte da segunda conferência | Plurais certos poupados | Deslizes mantidos | Ainda estragam |
|---|---|---|---|
| Wikipédia, texto atual | 15 de 15 | 123 de 125 | 0 de 123 |
| páginas digitalizadas do Wikisource, texto antigo | 29 de 51 | 33 de 41 | 22 de 55 |

Em texto antigo, "haver" é muitas vezes "obter" ("tudo o que houveram na viagem"), e nenhum sinal da frase decide. A pergunta desta rodada é outra: **o PROOFREAD deve corrigir "haver" sozinho em texto antigo?** O plano responde que não: aponta, explica e deixa a decisão com a pessoa.

## Mudança (T3)

1. A regra da segunda tentativa da v0.32 (`4cb9a9b`) volta como estava.
2. **Grafia antiga.** Se há uma grafia anterior às reformas até 1.500 caracteres antes ou depois do verbo ("elle", "annos", "quaes", "assumpto", "hum", "ſ", "theatro", "mui"), "haver" é **sugerido**, nunca corrigido sozinho. A mensagem diz que ali o verbo pode querer dizer obter ou ter. A busca é local, para que uma citação antiga não mude o tratamento do resto de um trabalho atual.

A detecção é separada da que o roteador usa (`infer_time_of_text`), que não muda. Nenhum verbo que hoje não é apontado passa a ser. Teste vermelho antes; no máximo duas tentativas.

Fica de fora o texto antigo em edição de grafia atualizada: nele não há sinal, e "haver" continua corrigido.

Estimativa no desenvolvimento, que são todos os casos da v0.32, com um protótipo ajustado neles, só em "haver":

| | Texto atual | Wikisource |
|---|---|---|
| plurais certos que a regra da v0.32 ainda corrigia | 0 de 7 | 26 de 87 |
| com a grafia antiga | 0 de 7 | 4 de 87 |
| deslizes que passam de corrigidos a sugeridos | 5 de 343 | 35 de 104 |

Em 80 mil parágrafos de texto atual, a detecção acha sinal em 0,3% (Wikinotícias) e 1,5% (Wikipédia), quase sempre por palavra estrangeira.

## Conferência

Duas fontes que nenhuma rodada abriu para estes verbos, em `scripts/experiments/v033_old_spelling.py`, no mesmo commit:

- **texto atual:** as três partes restantes da Wikipédia de 01/12/2026 (páginas 5.024.909 a 8.032.091), com o hash conferido;
- **texto antigo:** os textos em português do Project Gutenberg, menos os 12 livros que o projeto já leu.

Entram as correções automáticas do código congelado, com registro formal, na ordem de um hash: no máximo 250 por fonte e seis por livro. Passagem que já esteja nos casos da v0.32 sai.

**Leitura antes da medida:** leio todas e registro, com o hash da lista, as que estragam um plural certo. Só depois rodo o código novo. Na dúvida, conta como deslize.

## Critérios

Uma vez, código congelado contra o novo, registro formal declarado, **cada fonte por si**:

1. **Texto atual, plurais certos:** 85% ou mais deixam de ser corrigidos sozinhos.
2. **Texto atual, deslizes:** 95% ou mais continuam corrigidos.
3. **Texto atual, precisão:** no máximo 3% das correções que restam estragam um plural certo (era 8% na soma).
4. **Texto antigo, plurais certos:** 85% ou mais deixam de ser corrigidos sozinhos (era 60%).
5. **Texto antigo, deslizes:** 85% ou mais continuam **apontados**, corrigidos ou sugeridos.
6. **Precisão na soma das duas fontes:** no máximo 8%, como na v0.32.
7. **Nada novo:** nenhum caso passa a ser corrigido, e nenhum caso sem aviso passa a ter aviso, nem com o registro sem declarar. Vale para todos os casos coletados, não só para os lidos.
8. **Conjuntos já lidos:** nenhum tipo de erro injetado cai em percepção; R9 sem linha perdida.

O critério 5 é mais brando que o da v0.32 de propósito: deixar de corrigir sozinho em texto antigo é a mudança, não um efeito dela. Publico quantos deslizes passam a sugestão.

**Se qualquer critério falhar, a mudança sai da versão.** Nenhum ajuste depois da conferência.

## Parada

Se passar: qualificação local com o pacote, CI manual, merge, tag, pre-release e página. Se não passar: uma segunda tentativa só com fontes que ninguém abriu; sem elas, merge só do registro.

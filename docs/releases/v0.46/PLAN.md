# Plano da v0.46: um corte pedido não é uma falha

Aberta em 26/12/2026, logo depois da v0.45, por ordem permanente do mantenedor. O defeito apareceu em uso real, nas sessões da [v0.43](../v0.43/AUDIT.md): alguém pede um texto mais curto, a Skill entrega um texto curto e certo, e o `compare` reprova. Num dos casos a Skill entregou a mensagem certa e avisou a pessoa de que o verificador tinha reprovado. Eram 22 falhas por causa de dois valores novos, "12" e "28 de maio de 2021".

## As duas causas

1. **O relatório diz "não está na fonte" quando está.** Uma citação conta como um bloco só, e os valores dentro dela não eram vistos. Quem conta com as próprias palavras o que a fonte põe entre aspas era acusado de inventar o número. Dois erros menores levam ao mesmo lugar: "14.308.215." no fim da frase era lido como versão de programa, e "Nessa quarta (3)" não era lido como dia da semana.
2. **Tudo ou nada.** Com um corte pedido, o que ficou de fora é pergunta, não falha. Mas bastava um valor novo no texto para cada nome, data e número cortado voltar a ser falha.

## A regra

- **Valor que está numa citação da fonte** vira pergunta, com mensagem verdadeira ("está na fonte só dentro de uma citação; confira se aqui diz o mesmo"). Só quando alguma palavra vizinha veio junto: trocar "340 vagas" por "58 creches" continua sendo falha, mesmo que "58 famílias" esteja numa citação.
- **Um valor novo mantém como falha só os cortes do mesmo tipo**, os que ele pode ter substituído: quantidade com quantidade, data com data. O valor novo continua sendo falha.
- **Nome, citação ou endereço novo continua mantendo todos os cortes como falha**, como antes. Nome inventado é grave demais para afrouxar.
- Sem pedido de encurtar, a segunda parte não se aplica.

Dois testes da v0.11 foram reescritos, porque fixavam o "tudo ou nada" para data e quantidade. O texto continua reprovado nos dois. O teste do nome novo ficou como estava.

## Desenvolvimento

61 textos encurtados das sessões `v043-conf2`, com pedido de corte:

| | antiga | nova |
|---|---|---|
| textos reprovados | 18 | 13 |
| falhas no total | 197 | 103 |
| alterações plantadas que escapam (264) | — | 0 |

Sem pedido de corte, 80 textos de todos os tipos: 61 reprovados nas duas versões, nenhuma alteração perdida em 328.

## Conferência

Com `scripts/experiments/v046_requested_cuts.py`, depois deste commit, sem nenhuma sessão nova. São os textos encurtados que a Skill escreveu em `v042-conf`, `v042-conf2` e `v043-conf`: **167 textos de 92 fontes**, contados antes de escrever este plano. Nenhuma fonte está no desenvolvimento, e ninguém rodou esta medição neles.

Em cada texto o script planta alterações: três números e um dia da semana trocados, um nome trocado, um nome inventado e números trocados por outros que a fonte só tem em citação.

### Critérios

1. Textos reprovados com corte pedido: no máximo **80%** da antiga, e falhas no total no máximo **dois terços**. Se a antiga reprovar menos de 20 textos, não há o que provar, e reprova.
2. Texto reprovado só na nova: **nenhum**.
3. Alteração plantada que a antiga reprova e a nova não, ou em que o valor plantado deixa de ser falha: **nenhuma**.
4. Sem pedido de corte, todos os tipos de texto: **nenhum** muda de reprovado para outra coisa, e **nenhuma** alteração plantada se perde.
5. Leio cada texto que deixou de ser reprovado e cada valor que virou pergunta por estar numa citação. Valor que não diz o mesmo que a citação: no máximo **10%**. Valor errado que deixou de ser falha por outro motivo: **nenhum**.
6. Tempo: no máximo **15%** mais lento, pelo melhor de cinco rodadas alternadas.

Se um critério falhar, a mudança sai ou tem uma segunda tentativa, com textos novos.

## O que isso não prova

- Que o texto encurtado é bom. O `compare` só diz o que conferir.
- Que não há mais falha falsa em texto encurtado. Sobram as de causa, de negação e de modo ("deve", "pode"), que esta versão não toca.
- As alterações plantadas são simples. Um valor certo ligado ao fato errado, com palavras vizinhas parecidas, vira pergunta, não falha.
- Quem lê os valores é quem escreveu a regra.

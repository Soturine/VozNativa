# Auditoria da v0.86

## O que muda

- **Enem de 1998 a 2026, sem buraco.** Entram 18 edições: de 1998 a 2012, 2014, 2015 e 2021. Cada uma traz o endereço oficial, o dia da leitura e o `sha256` do arquivo lido.
- **A página inteira em português.** `rubric --plain` mostrava as regras em inglês. O JSON não muda.
- **Regra de prova acaba com o ano dela.** Um texto datado de novembro de 2027 recebia a regra do Enem 2026. Agora a resposta é que não há regra registrada.
- **A página avisa que resume.** Em português, o resumo parecia citação, e o agente o punha entre aspas como se fosse do edital.
- **Pergunta sobre prova se responde com a regra.** Antes, "dava para fazer em forma de poema?" fazia o agente escrever um poema.

O guia é [Regras de provas e manuais](../../guide/STANDARDS.md).

## Resultado

Perguntas novas a cada leva, ao mesmo agente (Sonnet), duas vezes cada. Entre uma leva e outra houve conserto:

| Leva | Sem a Skill, com web | Com a Skill |
|---|---|---|
| 1. Enem antigo | 9 de 16 | 14 de 16 |
| 2. Enem antigo, depois do conserto na Skill | 12 de 16 | 16 de 16 |
| 3. "o que o edital dizia", várias provas | não medido | 16 de 16 |

A primeira leva reprovou no critério de consultar a regra (14 de 16, e o limite era 15). A segunda reprovou nas aspas (5 respostas, e o limite era 1). A terceira passou.

Sem a Skill, o agente podia buscar na web, mas quase sempre respondeu de memória: só 2 das 16 sessões da primeira leva buscaram. Sobre 2012, 2014 e 2015 ele disse que ferir os direitos humanos só zerava a competência 5. Os documentos oficiais desses anos dizem que zerava a redação (em 2012, só o caderno de prova diz).

## De onde vêm as regras antigas

- O [repositório do Inep](https://riep.inep.gov.br/) guarda os cadernos de 1998 a 2008, a portaria de 2009 e os editais de 2011 e 2021. O site do Inep tem os cadernos de 2009 a 2021 e os editais de 2014 e 2015.
- O edital de 2012 foi lido na cópia do Instituto Federal do Paraná. O arquivo oficial registrado é o caderno.
- Dos cadernos de 1998 a 2008 só se sabe o ano. O registro diz isso (`dated_by: year`).

## Limites

- **De 1998 a 2010, os documentos lidos não dizem o que dá zero.** Eles trazem as instruções ao candidato. O edital da prova regular de 2010 não foi achado.
- **Em 2021, o edital não diz quais são as cinco competências.** Ele remete à cartilha daquele ano, que não foi achada.
- A pessoa precisa chamar a Skill pelo nome, ou já estar nela.
- Li, resumi e traduzi sozinho. Ninguém de fora conferiu.
- Falta o manual da Unesp 2027.

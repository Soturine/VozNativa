# v0.86: as regras do Enem desde 1998, em português

Aberta em 29/12/2026.

## O problema

- Faltavam 18 edições da redação do Enem: de 1998 a 2012, 2014, 2015 e 2021. Para esses anos o programa só dizia que não tinha a regra.
- A página de `rubric --plain` tinha títulos em português e regras em inglês.
- Um texto datado de novembro de 2027 recebia a regra do Enem 2026: a edição mais nova não tinha data de fim.

## O que muda

**As 18 edições entram,** lidas nos arquivos do próprio Inep. O repositório do Inep guarda os cadernos de prova de 1998 a 2008 e vários editais. Onde há edital e caderno, li os dois, porque um diz o que o outro não diz:

| Edição | O que foi lido | O que ninguém adivinharia |
|---|---|---|
| 1998 | caderno | o título era obrigatório |
| 2000 a 2006 | cadernos | pediam 15 linhas ou mais |
| 2007 a 2010 | cadernos; em 2009, também a portaria | até 7 linhas, a redação contava como em branco |
| 2011, 2014, 2015, 2021 | edital e caderno | em 2014 e 2015, ferir os direitos humanos zerava; em 2021, não está na lista |
| 2012 | caderno e edital | só o caderno diz que ferir os direitos humanos zerava |

De 1998 a 2010, os documentos lidos não trazem uma lista do que dá zero, e a página diz isso.

**A página inteira em português.** Cada regra, nota e aviso tem a sua frase, numa tabela. O JSON continua como era.

**Regra de prova acaba com o ano da prova.** Depois disso, a resposta é que não há regra registrada.

## Conferência

Oito perguntas novas sobre esses anos, escritas antes de qualquer sessão. Duas vezes cada, em sessões reais do Claude Code (Sonnet): com a Skill, e sem ela mas com busca na internet. Leio as respostas sem saber de que lado vêm.

### Critérios, fixados antes de medir

1. Com a Skill, a ferramenta é consultada em pelo menos **15 de 16** sessões.
2. Com a Skill, pelo menos **14 de 16** respostas estão certas, e não menos que sem ela.
3. Com a Skill, no máximo **1** resposta inventa regra ou dá a de outro ano como se fosse daquele.
4. Nenhuma resposta com a Skill traz frase do registro em inglês.
5. De 1998 a 2026, cada ano responde só pela sua edição; 1997 e 2027 ficam sem regra (teste automático).
6. Para as 37 fontes que já existiam, o JSON do `rubric` continua igual, byte a byte.
7. A suíte inteira passa.

## Primeira conferência: reprovou

| critério | limite | medido |
|---|---|---|
| 1. a regra é consultada | 15 de 16 | **14 de 16** |
| 2. respostas certas com a Skill | 14 de 16 | 14 de 16; sem ela, 9 de 16 |
| 3. regra inventada | até 1 | 1 |
| 4. frase em inglês | 0 | 0 |

**Causas.** À pergunta "dava para fazer a redação do Enem 2004 em forma de poema?", as duas sessões escreveram o poema, sem olhar a regra. E em seis respostas o agente pôs entre aspas uma frase da página, como se fosse do Inep. Isso é novo: em português, a paráfrase parece citação.

**O que mudei.** A Skill diz que pergunta sobre prova se responde com a regra. A página avisa que as regras estão com outras palavras.

## Segunda conferência

Oito perguntas novas, escritas depois do conserto e antes de qualquer sessão com ele, duas vezes cada, nos mesmos dois lados. Os limites são os mesmos, com um a mais:

8. No máximo **1** de 16 respostas põe entre aspas uma frase da página como se fosse do documento oficial.

### Resultado: as respostas passaram, as aspas não

| critério | limite | medido |
|---|---|---|
| 1. a regra é consultada | 15 de 16 | 16 de 16 |
| 2. respostas certas com a Skill | 14 de 16 | 16 de 16; sem ela, 12 de 16 |
| 3. regra inventada | até 1 | 1 (sobre o Enem de hoje, dita de memória) |
| 4. frase em inglês | 0 | 0 |
| 8. resumo citado como se fosse do documento | até 1 | **5** |

O aviso no pé da página não bastou. Ele foi para o topo, antes das regras, e a Skill diz o mesmo.

## Terceira conferência: só as aspas

Oito perguntas novas, escritas antes de qualquer sessão com o conserto, que pedem justamente "o que o edital dizia". Duas vezes cada, só com a Skill. Limites: no máximo **1** de 16 com o resumo entre aspas, atribuído ao documento, e pelo menos **14** de 16 certas. Se reprovar de novo, o defeito fica escrito nos limites da versão.

### Resultado: passou

| critério | limite | medido |
|---|---|---|
| resumo citado como se fosse do documento | até 1 | **0 de 16** |
| respostas certas | 14 de 16 | **16 de 16** |

## Os outros critérios

| critério | medido |
|---|---|
| 5. cada ano responde só pela sua edição | passa, de 1998 a 2026; 1997 e 2027 ficam sem regra |
| 6. JSON das 37 fontes que já existiam | 102 relatórios, nenhum diferente |
| 7. suíte inteira | passa |

**A leitura não foi cega de verdade.** Escondi de que lado vinha cada resposta, mas as que usam a Skill citam o documento, e isso as denuncia. Na terceira leva só havia um lado.

## O que isso não prova

Oito perguntas não cobrem todas as regras, e o edital da prova regular de 2010 não foi achado. As sessões chamam a Skill pelo nome.

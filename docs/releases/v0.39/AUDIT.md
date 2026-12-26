# Auditoria da v0.39: consolidação

Esta rodada não é a de uma regra. O mantenedor pediu qualidade no conjunto e uma prestação de contas do que falta. Foram dez frentes: **cinco mudam o produto, uma foi reprovada duas vezes e saiu, e quatro são registro**.

## O que muda para quem usa

| Situação | Antes | Agora |
|---|---|---|
| a reescrita troca "em agosto" por "em maio", "5% ao ano" por "ao mês", "o primeiro lote" por "o segundo", "pode-se inferir" por "deve-se" | passava em silêncio | reprova ou pergunta |
| escreve "80 quilômetros por hora" onde estava "80 km/h" | reprovava | aceita: é o mesmo valor |
| "Em 2019, mil pessoas" vira "Em 2019, milhões de pessoas" | passava em silêncio | reprova |
| uma palavra some, ou muda, dentro de uma citação que passa de um parágrafo para outro | passava em silêncio | pergunta, e diz onde |
| os parágrafos de uma dessas citações são juntados, sem mudar palavra | reprovava em 2 de cada 3 casos | aceita em quase todos |
| pede um resumo | cada corte reprovava, e o agente desistia de encurtar | com `--shorten-request`, o corte vira pergunta; valor trocado ainda reprova |
| "disse que que há risco" | nada | sugere tirar a repetição |
| pede ao atlas o referente "macaxeira", que é uma forma | "sem evidência" | diz qual é o referente certo |
| digita uma chave por engano num comando inválido | o erro repetia a chave | o erro não repete o que foi digitado |

## As frentes

| Frente | Resultado | Onde |
|---|---|---|
| C1. citação que atravessa parágrafos, no `compare` | **passou na primeira tentativa**, depois de reprovar duas vezes na v0.28 com outra ideia | [PLAN](PLAN.md) |
| C2. privacidade: erro, log, relatório, subprocesso | 18 chamadas com segredos fictícios; 1 vazamento, corrigido | `evals/test_v039_usage_error_secrets.py` |
| C3. valores que só têm algumas opções (mês, lado, ordinal, taxa) | reprovou na primeira tentativa e **passou na segunda** | [PLAN_VALUES](PLAN_VALUES.md) |
| C4. inventário das regras do `diagnose` | feito; conferido por teste | [DIAGNOSE_RULES](../../evaluation/DIAGNOSE_RULES.md) |
| C5. ferramentas de fora | LanguageTool medido ao lado e **não adotado** | [BENCHMARK](BENCHMARK.md) |
| C6. fontes para 1929 a 1993, DF e conversa | nenhuma utilizável; cada recusa tem o motivo | [SOURCES](SOURCES.md) |
| C7. matriz única | G1, L22 e Q02 deixam de se contradizer; fidelidade descrita modo por modo | [PROMISE_MATRIX](PROMISE_MATRIX.md) |
| C8. instalação limpa e uso real | pacote instalado do zero: teste de fumaça e 30 comandos; 20 sessões reais; pacote de revisão humana renovado | [PLAN_LIVE](PLAN_LIVE.md) |
| C9. reescrita fiel que o `compare` reprova | **reprovada duas vezes; saiu** | [PLAN_FAITHFUL](PLAN_FAITHFUL.md) |
| C10. "disse que que há" | **passou na primeira tentativa** | [PLAN_QUE](PLAN_QUE.md) |

Cada plano foi gravado antes do código, e cada lista de rótulos antes de qualquer contagem. A evidência bruta fica fora do Git, em `../v012-integral-evidence/v039-*`, com selo de hashes.

## O que não deu certo

- **O `compare` ainda recusa muito texto bom.** Em reescritas de um modelo pequeno, reprova perto de uma em cada três, e a maioria das reprovadas é fiel. A mudança que tentava resolver isso salvou 18 de 47 na primeira conferência e 21 de 65 na segunda; o plano pedia metade.
- **"nós entende" continua calado.** O benchmark mostrou a falta, mas em 190 mil páginas publicadas só três casos eram erro. Não há como conferir uma regra com isso.
- **O VozNativa não é corretor ortográfico.** O LanguageTool achou 119 de 120 letras trocadas e o VozNativa nenhuma. É escolha, e está dita.

## A citação que atravessa parágrafos

A v0.28 tentou decidir onde a citação termina e protegê-la, e falhou: uma aspa esquecida tem a mesma forma. Agora nada é protegido. O `compare` procura as palavras da passagem no outro texto e, se não as acha na mesma ordem, **pergunta**. Em 155 citações de textos novos, aponta toda palavra apagada ou trocada, todo número, acento e vírgula; antes não apontava nenhum. Nenhuma pergunta apareceu onde a citação ficou igual, nem em 863 mudanças de prosa do conjunto sorteado.

O custo: se o autor esqueceu uma aspa, mexer na prosa ao lado costuma gerar pergunta (70 de 90 casos).

## Uso real

Claude Code, `haiku`, textos inventados, pedidos gravados antes. A Skill foi acionada em **8 de 10** pedidos de texto e em nenhum dos 2 alheios.

- **Ganho visto:** sem a Skill, o modelo corrigiu a fala de um entrevistado entre aspas; com ela, não.
- **Perda vista:** num resumo, o texto com a Skill saiu pior. (Este registro dizia o mesmo de uma carta de 1911; a [leitura estava errada](PLAN_LIVE.md), corrigida em 26/12/2026: as duas versões erraram.)
- **No resto, empate.** São 20 sessões: descrevem, não provam.

## Regressão

Dez conjuntos já lidos: 4.691 linhas, 4.687 certas e 4 erradas, antes e depois; nenhuma perdida. Nos três conjuntos novos, 1.338 linhas, nenhuma perdida; três erros injetados que passavam agora são apontados.

## O que esta rodada não prova

Quem escreveu as regras, sorteou os textos e leu os casos foi o mesmo agente: a avaliação é **exploratória**. Não houve revisão humana. A 1.0 continua dependendo de H1 e H2.

## Decisões que cabem ao mantenedor

| | Decisão | A favor | Contra | Recomendo |
|---|---|---|---|---|
| D1 | adotar a regra de plural de `cf7188b` ([v0.38](../v0.38/AUDIT.md#decisão-que-cabe-ao-mantenedor)) | some com 149 de 170 avisos falsos; só sugere | perde 7 de 221 certos; reprovou por um aviso | adotar |
| D2 | adotar o `compare` de `deadd4c` ([PLAN_FAITHFUL](PLAN_FAITHFUL.md#decisão-que-cabe-ao-mantenedor-d2)) | salva um terço das reescritas fiéis; não calou nenhuma mudança de sentido | reprovou o critério duas vezes; traz um módulo e três listas para manter | não adotar por ora; repensar o papel do juiz |

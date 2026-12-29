# Plano da v0.81: a regra certa para cada prova

Aberta em 28/12/2026, por ordem permanente do mantenedor, sobre a branch da [v0.80](../v0.80/PLAN.md).

## O problema

O registro de normas tinha duas edições da cartilha do Enem, uma delas sem critério nenhum, e as instruções de uma revista. Quem pedisse ajuda com uma redação de 2019 recebia "nenhuma edição valia nessa data". Nenhuma universidade estava registrada, e quem tinha o manual do próprio curso não tinha onde pôr.

## O que muda

| Antes | Agora |
|---|---|
| Enem 2025 (só o nome) e 2026 (parte da página) | Enem 2013, 2016 a 2020 e 2022 a 2026, lidas no arquivo oficial |
| — | Encceja 2026 (médio e fundamental), Fuvest 2027, diretrizes da Unicamp |
| — | manuais da UFMG, UFPR, UFRJ e UFV |
| era preciso dar a data da prova | basta o ano: `--event-year 2019` |
| — | `standards changes`: o que entrou, saiu ou mudou entre duas edições |
| — | `--own <pasta>`: o manual do curso, lido junto com os registrados |
| tabelas lidas pelo leitor lento de YAML em dez módulos | o leitor rápido em todos |

Guia: [Regras de provas e manuais](../../guide/STANDARDS.md).

## Critérios

1. Toda edição registrada tem o endereço oficial, o dia da leitura e o `sha256` do arquivo lido.
2. Regra de um ano não aparece em outro. O teste de referência é a dos direitos humanos: zerava em 2013 e em 2016, foi suspensa pela Justiça em 2017 e saiu da lista em 2018.
3. Ano sem documento oficial encontrado fica sem regra, e o programa diz isso.
4. Nenhuma nota é produzida.
5. Duas regras válidas para o mesmo trabalho dão conflito, a não ser que a pessoa diga qual fica no lugar da outra.
6. Nenhum trecho dos documentos oficiais nem de redação é copiado para o repositório.
7. A suíte inteira passa.

## A regra registrada precisa chegar à resposta

Fiz seis perguntas ao agente (Sonnet), três vezes cada, com a Skill instalada: cinco sobre provas e uma sobre um resumo de TCC. Nas 15 sessões de prova, **só 2 chamaram a ferramenta**. Nas outras o agente respondeu de memória, e quase sempre errado: trocou a regra de 2017 pela de 2019, disse que em 2016 os direitos humanos só tiravam pontos da competência 5, inventou motivo de zero para a Fuvest. Quando chamou a ferramenta, acertou ou disse que aquele ano não está registrado.

A descrição da Skill, que é o que o agente lê para decidir se a usa, passa a dizer que ela serve para isso.

### Critérios da descrição, congelados antes das sessões

8. Com a descrição nova, a ferramenta é chamada em pelo menos **80%** das sessões das seis perguntas, e em pelo menos **80%** das de seis perguntas novas (`--set again`: outros anos, outras provas, outras palavras).
9. Leio as respostas das perguntas novas ao lado da regra registrada: pelo menos **80%** certas, e mais que sem a Skill.
10. Os pedidos comuns continuam a chamar a Skill: nos conjuntos `usual` e `conf2` da v0.50, no máximo **2 pontos percentuais** a menos que com a descrição da v0.80. Pedidos que não são para ela (`others`) não a chamam mais que antes, com a mesma folga.

Se o 8 ou o 10 reprovar, uma segunda descrição, medida em pedidos novos. Reprovando de novo, fica a descrição antiga.

### Primeira descrição: reprovou no critério 10

| | descrição da v0.80 | primeira descrição nova |
|---|---|---|
| 8. a ferramenta é chamada nas perguntas sobre provas e TCC | 2 de 15 | 18 de 18, e 18 de 18 nas perguntas novas |
| 9. respostas certas nas perguntas novas | 9 de 18, sem a Skill | 17 de 18 |
| 10. pedidos apressados que chamam a Skill (`conf2`) | 86 de 96 | **73 de 96** |
| 10. pedidos comuns (`usual`) | 72 de 72 | 72 de 72 |
| 10. pedidos que não são para ela | 0 de 48 | 0 de 48 |

Para caber a frase das provas, eu tinha cortado "a skill também cuida do pedido rápido" e trocado "não serve para achar um dado" por "achar outros dados". Perguntas como "O que eu preciso saber daqui?" deixaram de chamar a Skill.

### Segunda descrição, congelada antes das sessões

Parte da descrição da v0.80, diz no fim que a Skill confere a regra de prova, TCC, revista ou edital, e acrescenta "o que importa saber" aos pedidos de resumo. Saiu de cinco tentativas, comparadas em `conf2`, que por isso virou conjunto de desenvolvimento:

| tentativa | pedidos apressados de `conf2` que chamam a Skill |
|---|---|
| descrição da v0.80 | 86 de 96 (90%) |
| 1 e 2, frase das provas no meio ou no fim | 54 de 64 (84%), cada uma |
| 3, a da v0.80 com a troca só no fim | 78 de 96 (81%): "O que eu preciso saber daqui?" caiu de 6 para 0 em 6 |
| **4, a mesma com "o que importa saber"** | **59 de 64 (92%)**, e 12 de 12 nas perguntas de prova |
| 5, a quarta com "normas (prova como o Enem, TCC…)" | 57 de 64 (89%) |

Os limites são os mesmos, em pedidos escritos antes de ela ser testada: `conf3` da v0.50 (16 pedidos apressados e 8 que não são para ela), `usual`, e `--set third` (seis perguntas sobre provas e TCC). Seis sessões por pedido comum e três por pergunta. **Reprovando, fica a descrição antiga.**

### Resultado: a segunda descrição também reprovou

| | descrição da v0.80 | segunda descrição | limite |
|---|---|---|---|
| 8. a ferramenta é chamada nas perguntas novas sobre provas e TCC | não medido nestas (5 de 18 nas do desenvolvimento) | **18 de 18** | 80%: passou |
| 9. respostas certas nessas perguntas | 8 de 18, sem a Skill | **17 de 18** | 80%, e mais que sem a Skill: passou |
| 10. pedidos apressados que chamam a Skill (`conf3`) | 87 de 96 (91%) | **83 de 96** (86%) | no máximo 2 pontos a menos: **reprovou** |
| 10. pedidos comuns (`usual`) | 72 de 72 | 72 de 72 | passou |
| 10. pedidos que não são para ela | 0 de 48 | 0 de 48 | passou |

**Fica a descrição da v0.80.** A diferença são quatro sessões, três delas no pedido "Resumo de uma linha, vai." (5 de 6 contra 2 de 6), e pode ser acaso. Mas a regra foi escrita antes de medir.

A resposta errada com a Skill disse que na Fuvest "não existe uma quantidade tolerada" de cópia. O guia fala em cópia "total ou parcial" e não diz quanto. Sem a Skill, os erros foram dar 7 linhas como mínimo do Encceja (são 5), dar a regra atual dos direitos humanos para 2014 e dizer que copiar a coletânea não anula na Fuvest.

O que isso quer dizer na prática: quem chama a Skill pelo nome, ou já está nela, tem as regras de prova por ano. Quem só pergunta "o que zera no Enem?" ainda pode receber resposta de memória.

## O que isso não prova

- Os critérios foram lidos e resumidos por mim, em cada arquivo. Ninguém de fora conferiu.
- As cartilhas de 2023 a 2025 têm a camada de texto danificada e foram lidas como imagem.
- As datas de 2013 a 2022 são as do fechamento do arquivo, porque não achei a página que o anunciou.
- Saber a regra não melhora a redação. Falta medir se o agente a aplica bem.

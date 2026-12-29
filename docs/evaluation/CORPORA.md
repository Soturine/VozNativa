# Em que textos o VozNativa foi medido

Esta página diz com que textos reais o programa foi medido, de quem são, com que licença, **e o que falta**. Vale para a v0.93.

Nenhum destes textos está no repositório. O que fica aqui é o manifesto de cada sorteio, em `evals/`, com o endereço e a versão de cada texto, para outra pessoa refazer a coleta. Se um texto serviu a duas rodadas, conta uma vez.

## Textos reais, por fonte

A tabela sai dos manifestos, por `python scripts/corpora_table.py`, e um teste reprova se ela envelhecer.

<!-- corpora:start -->
| Fonte | Tipo de texto | Variedade | Textos | Palavras | Ano dos textos | Licença |
|---|---|---|---:|---:|---|---|
| [SciELO Brasil](https://www.scielo.br) | artigo científico | Brasil, com alguns autores de Portugal | 3.344 | 9.757.576 | 1982 a 2026 | CC BY 4.0 |
| [Global Voices em Português](https://pt.globalvoices.org) | reportagem, muitas traduzidas | Brasil e Portugal | 2.578 | 2.362.672 | 2005 a 2026 | CC BY 3.0 |
| [Wikinotícias](https://pt.wikinews.org) | notícia | Brasil | 5.886 | 1.607.453 | sem ano no manifesto | CC BY 4.0 |
| [Câmara dos Deputados](https://dadosabertos.camara.leg.br) | discurso de plenário | Brasil, vários estados | 1.072 | 511.472 | 2022 a 2026 | domínio público, citando a fonte |
| [Wikisource](https://pt.wikisource.org) | livro, carta, discurso e lei antigos | Brasil e Portugal | 592 | 221.575 | 1823 a 1979 | obra em domínio público, transcrição CC BY-SA 4.0 |
| [Wikipédia](https://pt.wikipedia.org) | verbete com citação estrangeira | Brasil e Portugal | 74 | 6.978 | sem ano no manifesto | CC BY-SA 4.0 |
| [SciELO Brasil](https://www.scielo.br), em PDF | artigo científico | Brasil, com alguns autores de Portugal | 60 | não contadas | 1997 a 2024 | CC BY 4.0 |
| [Zenodo](https://zenodo.org), em Word | documento acadêmico | autores de vários países, sem separar | 129 | não contadas | sem ano no manifesto | CC BY 4.0 |
| [Zenodo](https://zenodo.org), em PDF | documento acadêmico | autores de vários países, sem separar | 65 | não contadas | sem ano no manifesto | CC BY 4.0 |
<!-- corpora:end -->

Fora da tabela, porque não têm manifesto por texto:

- **Stack Overflow em português:** 627.855 parágrafos de perguntas e respostas, CC BY-SA 3.0 ou 4.0. É o que há de escrita apressada e sem revisão ([v0.88](../releases/v0.88/PLAN.md)).
- **Lista de palavras contadas:** saiu de despejos públicos da Wikipédia e do Wikisource. É contagem, sem texto.
- **Documentos privados:** usados só para calibrar, com autorização, na máquina do mantenedor. Nenhum texto, nome ou número por documento é publicado ([PRIVATE_PILOT.md](PRIVATE_PILOT.md)).

O inventário completo de fontes, com as que foram recusadas e por quê, está em [LICENSING.md](../policy/LICENSING.md) e nas fichas de `voznativa/data/corpora/`.

## O que cada tipo de texto permite dizer

| Tipo de texto | O que já foi medido | O que ainda não se sabe |
|---|---|---|
| artigo científico | avisos falsos em artigos inteiros; `compare` em resumos | rascunho de aluno, antes de qualquer revisão |
| notícia e reportagem | avisos falsos; `compare`; resumos pedidos | — |
| discurso de plenário | avisos em fala transcrita e pouco revisada | conversa do dia a dia |
| livro, carta e lei antigos | o programa não moderniza a grafia nem troca palavra que mudou de sentido | décadas de 1930 a 1980, quase sem texto |
| pergunta e resposta de fórum | descuidos de quem escreve com pressa | mensagem de celular, rede social |
| redação de prova | as regras de cada exame, por ano | nada foi medido em redação de candidato: são de pessoas que não autorizaram, muitas menores de idade |

## Lacunas

| Lacuna | Situação | O que destrava |
|---|---|---|
| Conversa espontânea | os corpora abertos proíbem uso comercial ou obra derivada; as gravações com licença livre [não têm transcrição](../releases/v0.54/SOURCES.md) | uma transcrição revista por gente, com licença livre |
| Vocabulário de 1932 a 1993 | o atlas para em 1931 | uma obra do período em domínio público, ou autorização |
| Distrito Federal | nenhum levantamento de vocabulário publicado foi encontrado | um levantamento publicado |
| Rascunho de aluno | nenhum corpus com licença | textos cedidos por escrito pelos autores |
| Português de Portugal | entra misturado nas fontes, sem medida própria | separar por autor e medir à parte |
| África e Timor | só o que aparece em reportagens | fonte com licença e leitor da variedade |

Onde falta texto, o programa **diz que não tem evidência**, em vez de preencher com a de outro lugar ou de outra época.

## Limites

- Quem escreveu as regras é quem leu os resultados. Nenhuma leitura é de revisor de fora; essa revisão espera pessoas.
- Texto publicado já passou por revisão, então tem poucos descuidos: serve para medir aviso falso, não para saber quantos erros o programa encontra.
- Quantidade não é representatividade. Meio milhão de palavras de plenário continuam sendo fala de deputado.

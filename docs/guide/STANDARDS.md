# Regras de provas e manuais

O VozNativa guarda as regras de algumas provas e universidades, cada uma lida no documento oficial. Ele diz o que a sua redação ou o seu trabalho precisa cumprir, confere o que dá para contar e separa o que só uma pessoa pode julgar. **Nunca dá nota.**

## O que há hoje

| Documento | Tipo (`--document-type`) | Edições |
|---|---|---|
| Redação do Enem | `redacao-enem` | 2013, 2016 a 2020, 2022 a 2026 |
| Redação do Encceja | `redacao-encceja-medio`, `redacao-encceja-fundamental` | 2026 |
| Redação da Fuvest | `redacao-fuvest` | 2027 |
| Redação da Unicamp (Comvest) | `redacao-unicamp` | diretrizes de 2025, ainda em uso na prova de 2027 |
| TCC, monografia, dissertação e tese | `tcc`, `monografia`, `dissertacao`, `tese` | UFMG 2025, UFPR 2024, UFRJ 2023, UFV 2026 |
| Artigo para a revista Alfa (UNESP) | `artigo-cientifico` | página lida em 21/12/2026 |

`voznativa standards list` mostra a lista completa, e `voznativa standards show <id>`, os critérios, o endereço oficial e o dia da leitura.

**O que falta:** as cartilhas do Enem de 2012, 2014, 2015 e 2021 não foram achadas no site do Inep, e de 1998 a 2011 não procurei documento próprio da redação. Para esses anos o programa responde que não tem a regra. Ele não usa a de outro ano.

## Cada ano com a sua regra

As regras mudam. Desrespeitar os direitos humanos zerava a redação em 2013 e em 2016. Em 2017 a cartilha ainda trazia a regra, mas a Justiça a suspendeu, e o Supremo Tribunal Federal manteve a suspensão na véspera da prova. Desde 2018 ela não está na lista. A competência 5 continua a pedir respeito aos direitos humanos em todos os anos.

Por isso, diga o ano da prova:

```bash
voznativa rubric redacao.txt --document-type redacao-enem --event-year 2019
```

Para ver o que mudou de uma edição para outra:

```bash
voznativa standards changes inep-enem-redacao-cartilha-2023 inep-enem-redacao-cartilha-2024
```

## Trabalho acadêmico

```bash
voznativa rubric tcc.txt --document-type tcc --authority UFMG
```

O programa conta as palavras do resumo e procura as partes obrigatórias que aparecem no texto. Capa, folha de rosto e margens se conferem no documento. Sem `--authority`, ele só lista as universidades que conhece: a regra de uma não vale para as outras. E o curso ou o programa de pós-graduação pode ter regras próprias, que vêm antes.

## O manual do seu curso

Escreva um arquivo `.yml` numa pasta sua, com o nome igual ao `id`. Use `voznativa standards show ufmg-trabalhos-academicos-2025` como modelo. Depois:

```bash
voznativa rubric tcc.txt --document-type tcc --authority UFMG --own minhas-regras
```

- Com `replaces: ufmg-trabalhos-academicos-2025` no arquivo, o seu manual fica no lugar do registrado.
- Sem isso, os dois valem para o mesmo trabalho, e o programa avisa do conflito em vez de escolher.
- O arquivo é só lido. Ele não vai para o pacote nem para a internet.

O que dá para conferir sozinho (`check`):

| `type` | Confere |
|---|---|
| `word_range` | total de palavras |
| `labelled_block_words` | palavras de uma parte com título, como RESUMO |
| `labelled_list_count` | quantos itens há numa lista, como as palavras-chave |
| `required_labels` | partes que precisam existir |
| `required_sections` | títulos em Markdown que precisam existir |
| `forbidden_terms` | palavras que não podem aparecer |

O resto fica como critério de leitura, sem resposta automática.

## Como uma regra entra

1. O documento vem do site de quem faz a prova ou do sistema de bibliotecas da universidade.
2. Fica registrado o resumo criptográfico do arquivo (`sha256`), para se saber qual versão foi lida.
3. Os critérios são escritos com outras palavras. O documento não é copiado para cá, nem as redações que ele traz.
4. A data é a da publicação. Quando nenhuma página a informa, vale o dia em que o arquivo foi fechado, e o registro diz isso.

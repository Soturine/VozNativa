# Regras de provas e manuais

O VozNativa guarda as regras de algumas provas e universidades, cada uma lida no documento oficial. Ele diz o que a sua redação ou o seu trabalho precisa cumprir, confere o que dá para contar e separa o que só uma pessoa pode julgar. **Nunca dá nota.**

## O que há hoje

| Documento | Tipo (`--document-type`) | Edições |
|---|---|---|
| Redação do Enem | `redacao-enem` | todas, de 1998 a 2026 |
| Redação do Encceja | `redacao-encceja-medio`, `redacao-encceja-fundamental` | 2026 |
| Redação da Fuvest | `redacao-fuvest` | 2027 |
| Redação da Unicamp (Comvest) | `redacao-unicamp` | diretrizes de 2025, em uso na prova de 2027 |
| Redação da Unesp (Vunesp) | `redacao-unesp` | 2024 a 2026 |
| Redação da UERJ | `redacao-uerj` | 2025 a 2027 |
| Redação da UFRGS | `redacao-ufrgs` | 2025 a 2027 |
| Redação da UFSC | `redacao-ufsc` | 2026 e 2027 |
| Redação da UnB (Cebraspe) | `redacao-unb` | 2027 |
| Redação da UFMS | `redacao-ufms` | 2027 |
| 2ª fase da OAB (FGV) | `prova-pratico-profissional-oab` | 46º a 48º Exame |
| Prova discursiva do CPNU 2 (FGV) | `prova-discursiva-cpnu` | 2025 |
| Prova discursiva da Polícia Legislativa da Câmara (Cebraspe) | `prova-discursiva-policia-legislativa` | 2026 |
| Prova discursiva da Fundação Florestal (FCC) | `prova-discursiva-fundacao-florestal` | 2026 |
| TCC, monografia, dissertação e tese | `tcc`, `monografia`, `dissertacao`, `tese` | UFMG 2025, UFPR 2024, UFRJ 2023, UFV 2026 |
| Artigo para a revista Alfa (UNESP) | `artigo-cientifico` | página lida em 21/12/2026 |

`voznativa standards list --plain` mostra essa lista no terminal, e `voznativa standards show <id>`, os critérios, o endereço oficial e o dia da leitura.

**De onde vem a regra do Enem:** da cartilha de redação em 2013, de 2016 a 2020 e de 2022 a 2026. Nos outros anos, do edital, da portaria ou do caderno de prova. De 1998 a 2010, os documentos lidos trazem as instruções ao candidato, mas não uma lista do que dá zero. O edital da prova regular de 2010 não foi achado.

**O que falta:** o manual da Unesp 2027. O servidor da Vunesp não aceita leitura automática, e o programa não contorna isso. Para um ano sem documento, o programa responde que não tem a regra. Ele não usa a de outro ano.

**Concurso:** a regra é do edital de cada um. O Cebraspe e a FCC mudam a fórmula, os pesos e o número de linhas de um concurso para outro. As linhas da tabela valem só para o concurso citado.

## Cada ano com a sua regra

As regras mudam. O primeiro Enem, em 1998, pedia título; hoje ele é opcional. De 2001 a 2006 a redação precisava de 15 linhas; desde 2011, a que tem até 7 leva zero. Desrespeitar os direitos humanos zerava a redação de 2012 a 2016. Em 2017 a cartilha ainda trazia a regra, mas a Justiça a suspendeu, e o Supremo Tribunal Federal manteve a suspensão na véspera da prova. Desde 2018 ela não está na lista. A competência 5 continua a pedir esse respeito.

Por isso, diga o ano da prova:

```bash
voznativa rubric redacao.txt --document-type redacao-enem --event-year 2019 --plain
```

A página separa o que dá zero, o que tem outra consequência, o que se avalia lendo e o que o programa não consegue conferir. Sem `--plain`, sai o JSON completo.

Nem toda prova zera pelo mesmo motivo. Fugir ao tema dá zero no Enem, na Unesp, na UnB e na UFSC. Na UFMS dá nota 100, de 1.000. A UFRGS não publica no edital uma lista de motivos para zero, e a UERJ não publica como corrige a redação.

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
4. A data é a da publicação. Quando nenhuma página a informa, vale o dia em que o arquivo foi fechado. De um caderno de prova antigo, só se sabe o ano. O registro diz qual dos casos é.

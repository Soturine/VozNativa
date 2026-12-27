# Plano da v0.57: "devido as chuvas", "a dois anos atrás", "os mesmo artigos"

Aberta em 27/12/2026, durante as conferências da v0.55 e da v0.56, por ordem permanente do mantenedor. Este plano foi gravado antes do sorteio.

## O defeito

O item N23 da fila: erros comuns em trabalho de estudante que o `diagnose` não apontava. Testei vinte frases inventadas, e ele só via duas.

## A mudança

| Regra | Exemplo | Ação |
|---|---|---|
| `devido_a` | "devido as chuvas" → "às"; "devido o mau tempo" → "ao" | corrige sozinha fora do registro informal |
| `ha_time` | "a dois anos atrás" → "há" | sugere |
| `plural_agreement`, com a forma certa | "os mesmo artigos" → "mesmos" | sugere |
| `participle_agreement` | "uma vez definida as rotas" → "definidas" | sugeria; **saiu** na segunda conferência |
| `verb_agreement` | "existe muitos motivos" → "existem" | sugere |

Ficam de fora: "é devido o pagamento", "em relação a duas semanas atrás", "remonta a", "de 25 a 30 mil anos atrás", "daqui a muito tempo", "as primeira e segunda leis" e "existe muitas vezes". Em citação nada é corrigido, e perto de grafia antiga só há sugestão.

## Desenvolvimento

1.423 parágrafos com algum dos padrões, de quatro wikis pequenas (Wikilivros, Wikiversidade, Wikinotícias, Wikivoyage). Li 248 achados: um errado e um duvidoso. Os dois ficaram de fora depois da leitura. "Devido o", "devido os" e "devido as" acertaram em todos, e por isso corrigem sozinhos.

Duas regras parecidas foram recusadas antes do código, pela mesma leitura. "Foi entregue as chaves" se confunde com "foi adiada várias vezes". "Ocorreu duas reuniões" se confunde com "ocorreu dois dias depois".

## Conferência

Depois deste commit, `v057_slips.py` procura os padrões em partes da Wikipédia de 01/12/2026 que nenhuma rodada leu para estas regras: artigos e páginas de conversa. `sample` sorteia, uma por página, até 60 achados de cada tipo e fonte. Leio todos.

### Critérios

1. `devido_a`: no máximo **2%** de correções erradas.
2. Cada tipo de sugestão: no máximo **10%** de erradas. O tipo que passar disso sai.
3. Parágrafo corrigido que o `compare` reprova: **zero**.
4. Nos 5.952 textos publicados que o projeto já leu, no máximo **3** achados errados.
5. Achado da versão anterior que some sem outro no lugar: **zero**.
6. Tempo do `diagnose`: no máximo **5%** a mais.

Se um critério falhar, a regra sai ou tem uma segunda tentativa, com textos novos (`--split second`).

## Primeira conferência: reprovou

6.438 parágrafos novos. Li 430 achados.

| tipo | errados | lidos | limite |
|---|---|---|---|
| `devido_a`, corrigido sozinho | 3 | 116 | 2% |
| há/a de tempo | 6 | 77 | 10% |
| particípio | 9 | 71 | 10% |
| plural perdido | 2 | 87 | 10% |
| "existe algumas" | 1 | 75 | 10% |

Dos 374 parágrafos corrigidos, um foi reprovado pelo `compare`. Nenhum achado da versão anterior sumiu.

Três critérios não bastaram: a correção automática (2,6%), o particípio (12,7%) e o parágrafo reprovado. As causas:

- **Texto inteiro entre aspas.** O `diagnose` o corrige, porque é o texto a revisar. O `compare` aceita ali um acento novo, mas não uma palavra nova. Agora a troca de palavra é só sugerida.
- **Oração com verbo próprio.** "Devido o termo sofreu", "dado os cavaleiros se recusarem", "visto os critérios é subjetivo": o conserto é outro. O particípio sai; "devido" vira sugestão.
- **"Ter denunciado os jacobinos".** O particípio com auxiliar não concorda.

### Segunda tentativa

Os mesmos critérios, com os textos de `--split second`. Congelada neste commit, antes da coleta. Se o tipo passar do limite de novo, ele sai; se `devido_a` passar, vira sugestão.

## Segunda conferência: passou, sem o particípio

13.788 parágrafos novos. Li 475 achados.

| tipo | errados | lidos | limite | |
|---|---|---|---|---|
| `devido_a`, corrigido sozinho | 1 | 110 | 2% | passou |
| `devido_a`, só sugerido | 0 | 10 | 10% | passou |
| há/a de tempo | 1 | 81 | 10% | passou |
| plural perdido | 1 | 120 | 10% | passou |
| "existe algumas" | 1 | 71 | 10% | passou |
| particípio | 12 | 83 | 10% | **falhou de novo: saiu** |

| critério | resultado |
|---|---|
| 3. parágrafo corrigido que o `compare` reprova | 0 de 595 |
| 4. achados errados em 5.952 textos publicados | 0 de 15 |
| 5. achado da versão anterior que some | 0 |
| 6. tempo do `diagnose` | igual (−3%, dentro do ruído) |

O particípio saiu do programa, como o plano mandava. Sete dos doze erros são o mesmo caso, que a regra não conhecia: "visto os restos terem sido achados", em que "visto" quer dizer "já que" e não varia. Os outros são "tendo dado as ordens", "feita às pressas" sem o acento e "considerada os portões do norte". Uma versão futura pode tentar de novo com textos novos (item N26).

## O que isso não prova

- Quem lê os achados é quem escreveu a regra.
- Os textos vêm de wikis. Nada disso mede quantos desses erros a ferramenta deixa passar.

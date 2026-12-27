# Plano da v0.64: "ainda sim passou", "graças as doações", "os alunos tem"

Aberta em 27/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O defeito

O item N30 da fila. Reli documentos acadêmicos do piloto privado com o programa atual. O que ele aponta está quase todo certo, mas oito tipos de descuido passam sem aviso. Escrevi 21 frases inventadas, em outros assuntos, com esses e outros erros: ele via duas.

## A mudança

Tudo é **sugestão**: nada muda sozinho. As regras ficam em `voznativa/slips.py`.

| Regra | Exemplo | Sugere |
|---|---|---|
| `ainda_assim` | "fechou e ainda sim passou" | "ainda assim" |
| `ha_time` | "existe a séculos", "a algum tempo" | "há" |
| `lost_crase` | "graças as doações", "em relação os prazos" | "às", "aos" |
| `plural_accent` | "os alunos tem", "as caixas contém", "todos tem" | "têm", "contêm" |
| `number_clash` | "da empresas", "pelo atrasos" | uma das duas palavras está fora de número |
| `passive_agreement` | "destaca-se as escolas" | "destacam-se" |
| `participle_gender` | "foi realizado a contagem" | "realizada" |
| `double_preposition` | "de das duas ruas", "em no dia" | "das", "no" |

## Desenvolvimento

7.435 parágrafos de livros, cursos, notícias e guias dos projetos Wikimedia, de artigos e de páginas de conversa. A versão final das regras aponta 3.096 trechos. Li cerca de 500 deles, sorteados por tipo, em versões sucessivas.

Os alarmes falsos que achei viraram exceção e caso de teste: "em no máximo dez dias", "a que estão associados os fenômenos", "tanto o sítio quanto as casas", "peço que coloca-se" (é "colocasse"), "os barcos por este enviados", títulos com a palavra omitida ("a final da libertadores") e trechos em espanhol.

**Nos 6.928 textos publicados que o projeto já leu**, as regras apontam cerca de 100 trechos. Li todos: um errado, uma marca ("pela americanas.com"), que virou exceção.

**Quanto as regras veem.** Pus um descuido por vez em textos publicados corretos (`reach`):

| Regra | Vê |
|---|---|
| `ainda_assim` | 29 de 29 |
| `ha_time` | 23 de 32 (24 antes da segunda tentativa) |
| `lost_crase` | 150 de 150 |
| `plural_accent` | 30 de 150 |
| `number_clash` | 137 de 150 |
| `passive_agreement` | 24 de 27 |
| `participle_gender` | 18 de 18 |
| `double_preposition` | 147 de 150 |

`plural_accent` vê pouco de propósito: só acusa quando o sujeito está colado ao verbo. Em "as pessoas do bairro que tem" ou "os livros que tem em casa", só o sentido diz quem é o sujeito.

## Conferência

Depois deste commit, `v064_slips.py` procura os padrões em partes da Wikipédia de 01/12/2026 que nenhuma rodada leu para estas regras: artigos e páginas de conversa. `sample` sorteia, um por página, até 40 achados de cada tipo e fonte. Leio todos.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`).
2. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação. Dentro de aspas o `compare` reprova qualquer troca, e a mensagem do `diagnose` avisa: "stays as quoted unless a person decides".
3. Achado da versão anterior que some sem outro no lugar: **zero**.
4. Tempo do `diagnose`: no máximo **5%** a mais.
5. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Um achado é errado quando a frase estava certa ou quando a forma oferecida não serve ali. Trecho em outra língua ou citado conta como errado se a regra o acusa.

**Ajuste feito enquanto os textos eram colhidos, antes de ler qualquer um.** Apliquei as formas nos textos de desenvolvimento. Dos sete casos que o `compare` reprovou, cinco eram citações. Por isso o critério 2 diz "fora de citação", e a sugestão dentro de aspas passou a trazer o aviso que os erros já traziam. Também virou exceção o sobrenome ("a morte de dos Santos") e mais um caso em espanhol. O sexto caso era um defeito do `compare`: num texto que começa por marcador de lista ("* Aplica-se…"), ele tomava a primeira palavra por nome. Corrigido.

## Primeira conferência: reprovou

6.910 parágrafos novos. Li 502 achados.

| tipo | errados | lidos | limite 10% |
|---|---|---|---|
| `ainda_assim` | 0 | 48 | passou |
| `ha_time` | 7 | 53 | **falhou (13%)** |
| `lost_crase` | 2 | 80 | passou |
| `plural_accent` | 1 | 80 | passou |
| `number_clash` | 0 | 80 | passou |
| `passive_agreement` | 2 | 36 | passou |
| `participle_gender` | 6 | 45 | **falhou (13%)** |
| `double_preposition` | 6 | 80 | passou |

O critério 2 também falhou: fora de citação, quatro formas certas faziam o `compare` reprovar. Nenhum achado da versão anterior sumiu.

As causas:

- **"A" que não é "há".** "Dados relativos a anos anteriores", "condenou a décadas na prisão", "a meses ou anos do fim". Viraram exceção.
- **O texto é que é proposto.** Em "o artigo deve ser proposto a eliminação", falta a crase; "proposta" não serve. A regra agora só acusa "proposto" e "apresentado" quando nada veio antes do verbo.
- **O `compare`.** Em "1)Verifica-se", ele tomava a primeira palavra por nome. "Relacionadas os dados", corrigido para "aos dados", parecia uma causa nova. Em texto todo em maiúsculas, a forma oferecida vinha em minúsculas.
- Outros erros isolados também saíram: "em no contest", "a biografia de da vinci", "realizou-se dois anos depois".

### Segunda tentativa

Os mesmos critérios para todos os tipos, com os textos de `--split second`. Congelada neste commit, antes da coleta. O tipo que passar do limite de novo sai.

## Resultado da segunda tentativa: passou

6.811 parágrafos novos. Li 481 achados.

| tipo | errados | lidos |
|---|---|---|
| `ainda_assim` | 0 | 46 |
| `ha_time` | 1 | 48 |
| `lost_crase` | 3 | 80 |
| `plural_accent` | 0 | 80 |
| `number_clash` | 4 | 80 |
| `passive_agreement` | 2 | 31 |
| `participle_gender` | 1 | 36 |
| `double_preposition` | 6 | 80 |
| **total** | **17** | **481** |

| critério | limite | resultado |
|---|---|---|
| 1. achados errados, por tipo | 10% | o pior tem 7,5% |
| 2. forma oferecida que faz o `compare` reprovar, fora de citação | zero | zero em 1.432 formas; 12 dentro de citação |
| 3. achado da versão anterior que some | zero | zero |
| 4. tempo do `diagnose` | +5% | **+22% na primeira medida**; depois do ajuste abaixo, −19% |
| 5. suíte inteira; nada corrigido sozinho | — | passa |

**O tempo.** A primeira medida reprovou, e as regras não mudaram para resolver isso. Três trechos passaram a trabalhar menos, com o mesmo resultado:

- as regras novas só procuram quando há sinal delas na frase. Nos 21.156 parágrafos das três coletas, os 8.911 achados são os mesmos;
- a busca de marcadores ("não", "porque", "deve") testava cerca de 700 expressões em cada frase. Agora só testa as que começam por uma palavra da frase. Em 13.721 parágrafos, os 82.239 marcadores são os mesmos;
- o `compare` procurava cada nome no texto inteiro. Agora consulta a lista de palavras do texto. Em 500 comparações, os relatórios são idênticos.

O `compare` ficou de 11% a 13% mais rápido.

**Uma exceção entrou depois da leitura**: "em no maximo dez dias", sem o acento. Ela tira dois achados errados de 8.911 e nenhum certo. A tabela acima conta os dois como errados.

## O que isso não prova

- Quem lê os achados é quem escreveu as regras.
- O alcance foi medido com descuidos que eu mesmo pus, nos mesmos padrões das regras. Nos textos de estudantes ele será menor.

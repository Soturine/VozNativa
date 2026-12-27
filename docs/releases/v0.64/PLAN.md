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
| `ha_time` | 24 de 32 |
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

## O que isso não prova

- Quem lê os achados é quem escreveu as regras.
- O alcance foi medido com descuidos que eu mesmo pus, nos mesmos padrões das regras. Nos textos de estudantes ele será menor.

# Plano da v0.66: "se ele propor", "tinha chego", "foram realizado"

Aberta em 27/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O defeito

Escrevi 152 frases inventadas com as formas que os livros escolares dão como erradas. A v0.65 apontava 15. Junto vai o item N32 da fila, o particípio sem o plural ("foram realizado"), que saiu da v0.65 por errar 12,5%.

## A mudança

Tudo é **sugestão**: nada muda sozinho. As regras ficam em `voznativa/forms.py`.

| Regra | Exemplo | Sugere |
|---|---|---|
| `future_subjunctive` | "se ele propor", "quando você ver" | "propuser", "vir" |
| `short_participle` | "tinha chego" | "chegado" |
| `meio_adverb` | "está meia aberta" | "meio" |
| `needed_agreement` | "é necessário a presença" | "necessária" |
| `impersonal_se` | "tratam-se de casos" | "trata-se" |
| `cujo_article` | "cujo o autor" | "cujo" |
| `entre_mim` | "entre eu e ele" | "mim" |
| `ago_twice` | "há dois dias atrás" | "há dois dias" |
| `word_division` | "oque", "a cima", "por tanto," | "o que", "acima", "portanto" |
| `word_form` | "degrais", "cidadões", "lêm" | "degraus", "cidadãos", "leem" |
| `singular_accent` | "a caixa contêm" | "contém" |
| `hour_crase` | "das 8h as 18h" | "às" |
| `crase_aquele` | "a aquela rua" | "àquela" |
| `male_crase` | "à respeito de" | "a" |
| `why_form` | "Você saiu porque?", "o porque da pressa" | "por quê", "porquê" |
| `onde_aonde` | "não sei aonde está" | "onde" |
| `verb_government` | "assistir o jogo", "prefiro chá do que café" | "ao" |
| `attached_agreement` | "segue anexo as fotos" | "seguem anexas" |
| `look_alike` | "mandato de prisão", "mal estado" | "mandado", "mau" |
| `participle_number` (N32) | "foram vendido", "foi realizada duas reuniões" | "vendidos", "foram realizadas" |

- `participle_number` agora só acusa palavra que vem de um verbo; "eram calçado" e "são moderada a fortemente" ficam. Em "estão tentado ajudar" o aviso aparece sem forma, porque pode ser "tentando".
- Regência (`verb_government`), "há … atrás", "é necessário a" e o particípio são variantes comuns da fala: em registro informal, o plano de revisão não as trata como erro.
- Onde a escrita antiga usava a forma ("em quanto", "de vagar", "à respeito"), a regra se cala se há grafia antiga por perto.
- Palavra com maiúscula no meio da frase pode ser título ("a canção Aonde Está Você"): sem aviso ou sem forma.

**No `compare`**, três formas certas eram lidas como mudança de sentido, e foram corrigidas: "porque" que abre ou fecha uma pergunta pede uma causa, não a afirma; "devido àquela obra" continua a ser causa; "oque preciso" já dizia necessidade.

## Desenvolvimento

12.645 parágrafos dos projetos Wikimedia, de artigos e de páginas de conversa: cerca de 6.000 achados. Li até 45 de cada tipo, e o que estava errado virou exceção e caso de teste. Nos 6.928 textos publicados que o projeto já leu, o `diagnose` mostra 55 achados destas regras, e li todos. Um oferecia a forma errada: "em relação há 14 dias atrás", que agora vira "a 14 dias atrás". Outro acusa o "aonde" de uma crônica antiga. Mais vinte, quase todos da escrita antiga, ficam em silêncio por terem a grafia da época por perto.

Aplicadas uma a uma nos textos de desenvolvimento, as formas fazem o `compare` reprovar só dentro de citação e num caso de maiúscula solta ("OqUe").

**Quanto as regras veem.** Pus um descuido por vez em textos publicados corretos (`reach`):

| Regra | Vê |
|---|---|
| `participle_number` | 141 de 150 |
| `future_subjunctive` | 6 de 8 |
| `cujo_article` | 148 de 150 |
| `needed_agreement` | 20 de 38 |
| `impersonal_se` | 130 de 131 |
| `singular_accent` | 35 de 150 |
| `hour_crase` | 32 de 147 |
| `crase_aquele` | 113 de 113 |
| `ago_twice` | 123 de 150 |
| `word_division` | 142 de 150 |
| `why_form` | 13 de 17 |
| `onde_aonde` | 78 de 87 |

`singular_accent` e `hour_crase` veem pouco de propósito: acusam só quando o sujeito está junto do verbo, ou quando a frase mostra que se fala de horas.

## Conferência

Depois deste commit, `v066_forms.py` procura os padrões nos artigos 4380805 a 5024908 da Wikipédia de 01/12/2026 e em páginas de conversa. Fica de fora toda página de que as rodadas v0.55 a v0.65 colheram algum trecho. `sample` sorteia, um por página, até **20** achados de cada tipo e fonte. São vinte tipos, e leio todos os sorteados.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`).
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos, e a página das regras diz que a medida é pequena.
3. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação, em pelo menos 1.700 formas. Se a primeira parte não der tantas, a segunda metade dos mesmos arquivos entra só para isso.
4. Achado da versão anterior que some sem outro no lugar: **zero**.
5. Tempo do `diagnose`: no máximo **5%** a mais, na mediana de seis medidas, três em cada ordem.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Um achado é errado quando a frase estava certa ou quando a forma oferecida não serve ali. Trecho em outra língua ou citado conta como errado se a regra o acusa e a frase estava certa na língua dela.

### Emenda, antes de ler os achados

A colheita deu 1.791 parágrafos, todos de páginas de conversa: a v0.55 tinha colhido trechos de todas as páginas daquele arquivo de artigos, e a exclusão não deixou nenhuma. Sem ter lido nenhum achado, só as contagens, troquei o arquivo: os artigos vêm de 6524909 a 8024908 (`--split third`), fora as páginas que as rodadas v0.57 a v0.65 já colheram. As formas não chegaram a 1.700, então a segunda metade das conversas entra só para o critério 3, como previsto. Os critérios não mudaram.

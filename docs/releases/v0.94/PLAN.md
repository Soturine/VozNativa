# v0.94: o que o programa deixava passar

## Por que esta rodada

As rodadas anteriores mediram os avisos falsos. Faltava ler o contrário: **os descuidos que estão no texto e o `diagnose` não vê**. Li 120 parágrafos de fórum sorteados, 4.455 palavras. O programa apontava cerca de 47 descuidos e deixava passar cerca de 37. Os que mais se repetiam entre os perdidos eram três.

| O que passava | Tipo novo | O que o programa faz agora |
|---|---|---|
| "tranporte", "arqiuvo", "distibuido" | `typo` | sugere a palavra comum que está a uma letra de distância |
| "idéia", "vôo", "freqüência" | `old_accent` | sugere a grafia de depois de 2009 |
| "um requisição", "essa problema" | `article_gender` | sugere o artigo do gênero do nome |

As três são **só sugestão**. Nada passa a ser corrigido sozinho, e livro antigo fica como está.

### Como a regra de digitação evita trocar palavra boa

- Só fala quando nenhuma lista conhece a palavra e **uma só** palavra comum está a uma letra dela. "Ciculo" pode ser "ciclo" ou "círculo": não diz nada.
- Cala em palavra que a língua monta ("reaplicar"), em palavra de outra língua, em nome próprio, caminho de arquivo e código.
- Uma lista de 996 palavras raras, de ofício e estrangeiras diz o que nunca é erro ("cromite", "enunciante", "printado"). Saiu da leitura das palavras da Wikipédia, de textos publicados já usados e da metade de desenvolvimento do fórum. O arquivo é `voznativa/data/real_words_pt_br.json` e só tem palavras soltas.

## Conferência

O desenvolvimento usou só as partes `dev` e `conf` do fórum. A conferência usa `second` e `kept`, e os 180 artigos do sorteio `eighth`, que ninguém tinha aberto na data deste commit.

1. **Texto sem revisão.** 40.000 parágrafos, 20.000 de cada parte, semente 94. De cada um dos três tipos, sorteio 120 avisos (ou todos, se houver menos) e leio. É **falso** o aviso em palavra certa e também o que oferece a forma errada. Caso duvidoso conta como falso.
2. **Texto publicado.** Nos 180 artigos, leio todos os avisos dos três tipos.
3. **O que ainda passa.** 60 parágrafos novos dessas duas partes, semente 95: leio sem ver a saída do programa, anoto os descuidos e só então comparo com a v0.93 e a v0.94. Sem limite a passar: o número sai como der.

### Critérios

1. No texto sem revisão, no máximo **8%** de avisos falsos em **cada um** dos três tipos.
2. Nos artigos, os três tipos juntos: no máximo **8%** de falsos, ou no máximo dois avisos falsos se houver menos de 25.
3. Nenhuma correção automática nova.
4. Tempo: nos textos sem aviso novo, no máximo **10%** a mais que na v0.93. Nos textos com aviso novo o programa relê a frase com cada forma antes de oferecê-la, e esse custo é dito à parte.
5. A suíte inteira passa.

O tipo que reprovar no critério 1 ou 2 **sai da versão**; os outros ficam. Não há segunda leitura para o mesmo tipo nesta rodada.

## Resultado

**Texto sem revisão.** 40.000 parágrafos do fórum. Li 271 avisos dos três tipos.

| Tipo | Avisos | Lidos | Falsos | |
|---|---:|---:|---:|---|
| `typo` | 310 | 120 | 1 (0,8%) | passou |
| `old_accent` | 90 | 90 | 2 (2,2%) | passou |
| `article_gender` | 61 | 61 | 2 (3,3%) | passou |

**Artigos.** 180 artigos do sorteio `eighth`, 101 avisos dos três tipos, todos lidos: **11 falsos, 10,9%**. O limite era 8%: **reprovou**.

| Tipo | Avisos | Falsos |
|---|---:|---:|
| `typo` | 21 | **10** |
| `old_accent` | 78 | 0 |
| `article_gender` | 2 | 1 |

A causa é uma só. Em texto publicado quase não há erro de digitação, e a regra acusa o que é raro e certo: termo de medicina ("patência", "mentual"), palavra feita do nome de um autor ("meadiana"), palavra criada ("amefricana"), palavra estrangeira solta, e palavra partida ao meio pela extração do PDF ("fonoaud iológico").

**Decisão, pela regra escrita antes:** `typo` **sai da v0.94**. Sem ela, os outros dois tipos têm 1 falso em 80 avisos nos artigos. A regra volta na v0.95, com essas causas tratadas e textos que ninguém abriu.

**O que ainda passa.** Nos 60 parágrafos novos, 1.674 palavras, anotei 36 descuidos sem ver a saída do programa. A v0.93 aponta **18**, e a v0.94 aponta os mesmos **18**: nenhum dos 60 tinha acento de antes de 2009 nem artigo trocado. O que falta: palavra digitada errada (4), vírgula depois do sujeito (3), acento que depende da frase ("o ultimo caso", "sempre esta dando"), concordância com o sujeito depois do verbo ("será listado os pedidos") e palavra trocada ou faltando ("Eu não o que está dando").

**Depois da medida**, e sem mudar esses números, corrigi quatro dos cinco falsos do fórum e dos artigos: "canoas que vêem da outra margem" é "vêm", e "Um lança o erro, e o outro devolve" tem pronome, não artigo, e "o seu daquela página" também.

**Tempo.** O total sobe 7,9% em 500 parágrafos, contra a v0.93 (2,28 s para 2,46 s). O caso comum sobe 5% (2,90 ms para 3,05 ms).

## O que isso não prova

- Quem leu os avisos foi quem escreveu as regras.
- Nos 60 parágrafos novos os dois tipos não apareceram, então ali não há ganho a mostrar. O fórum é de depois de 2014, e acento de antes de 2009 aparece ali em 90 de 40.000 parágrafos. Em artigos, foram 78 avisos em 180.

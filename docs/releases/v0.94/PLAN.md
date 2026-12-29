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

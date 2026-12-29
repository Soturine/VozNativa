# v0.98: avisos falsos em artigo científico, terceira medida

## Por que esta rodada

Na v0.93 o limite de 8% de avisos falsos em artigos reprovou duas vezes: 14,9% e 13,9%. Trabalho acadêmico é o uso principal do VozNativa. Esta rodada trata as causas que sobraram e mede de novo, em artigos que ninguém abriu.

## O que muda

Reli os avisos falsos das duas leituras da v0.93. Das 83, a v0.97 ainda dava 30. Li também os avisos do sorteio `eleventh`, usado antes só para comparar versões.

| Causa | Exemplo | O que o programa faz agora |
|---|---|---|
| resposta de entrevistado depois de outra | "[…] de barcos novos (E4). Na medida que chega a cheia […] (E5)." | cala os avisos de gramática |
| fala anunciada | "Segundo a pescadora: Nós temos […]. Tem aqueles que não vão." | não comenta o "tem" |
| livro antigo copiado sem aspas | "os canaes eram peor caminho" | cala os avisos de acento em volta |
| latim e grego | "ultima ratio", "historia magistra vitae", "ante oculos" | cala |
| "os" e "as" que são pronomes | "Uma parte dos pescadores as pratica." | não pede plural |
| verbo com cara de substantivo sem acento | "mas também o influencia" | não pede acento |
| "devido a" com verbo adiante | "devido a junção das margens não permitirem" | não pede crase; quem escreve decide |
| palavra repetida de propósito | "[é é] (T.10)", "cada ser ser o que é" | cala |
| resultado curto que se repete | "Não houve diferença significativa." | não chama de parágrafo colado |

Nos artigos do sorteio `eleventh` saem 18 avisos, todos falsos, e não entra nenhum. Nas duas leituras da v0.93, os falsos caem de 30 para 18, e nenhum aviso certo se perde. **Nada disso é medida**: as correções foram feitas olhando esses textos.

## Conferência

180 artigos do sorteio `twelfth` de `scripts/v071_build_published_corpora.py` (SciELO Brasil, CC BY, 2026), nenhum repetido. O programa de coleta imprime só contagens, e nenhum texto foi aberto antes deste commit. `scripts/experiments/v071_published.py <saída> --twelfth` passa o `diagnose` em tudo. Leio todos os avisos.

É **falso** o aviso em que o texto está certo como está, ou em que o descuido existe mas a forma oferecida está errada. Grafia de Portugal e grafia de antes de 2009 não contam como falso quando o aviso diz a regra brasileira de hoje. Descuido em fala transcrita conta como falso. Caso duvidoso conta como falso. É a mesma regra da v0.93.

### Critérios

1. No máximo **8%** de avisos falsos, contando todos.
2. No máximo **8%** também **sem os tipos que não existiam na v0.93** (`old_accent` e `typo`). Eles quase nunca erram e são muitos: sozinhos, baixariam a taxa sem que o resto melhorasse. Este é o número que se compara com os 13,9%.
3. Correção automática errada: **zero**.
4. Nenhum tipo com dez avisos ou mais passa de **10%** de falsos.
5. Avisos da v0.97 que somem nesses textos: leio todos, e no máximo **um** podia ter ficado.
6. Tempo do `diagnose`: no máximo **5%** a mais que na v0.97.
7. A suíte inteira passa, e nada passa a ser corrigido sozinho.

**Não há segunda tentativa.** Se 1, 2 ou 4 reprovar, os documentos dizem o número medido e a versão não promete taxa. As mudanças só ficam se o critério 5 passar.

## O que isso não prova

- Quem lê os avisos é quem escreveu as regras.
- São artigos de um só acervo. Tese, monografia e relatório podem ter outras causas.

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

## Resultado

**O limite de 8% reprovou pela terceira vez.** Li os 412 avisos dos 180 artigos (1.009.252 palavras).

| Critério | Medido | |
|---|---|---|
| 1. até 8% de falsos, contando todos | 43 de 412 (10,4%) | reprovou |
| 2. até 8% sem `old_accent` e `typo` | 39 de 256 (15,2%) | reprovou |
| 3. correção automática errada | 0 de 2 | passou |
| 4. nenhum tipo com dez avisos ou mais acima de 10% | `missing_accent` 9 de 26, `written_apart` 5 de 17, `comma_after_joint` 4 de 11, `plural_agreement` 2 de 10, `connective` 2 de 12 | reprovou |
| 5. avisos da v0.97 que somem | 1, em fala transcrita, falso pela regra | passou |
| 6. tempo | igual ao da v0.97 | passou |
| 7. suíte, nada novo corrigido sozinho | passa | passou |

Como o plano manda, **as mudanças ficam e a versão não promete taxa**. O número que se compara com os 13,9% da v0.93 é 15,2%: não melhorou. Nos artigos novos, as regras desta rodada só calaram um aviso.

**Onde estão os falsos.** Em 148 dos 180 artigos não há nenhum.

| Causa | Avisos |
|---|---:|
| fala transcrita | 14 |
| o texto está certo como está | 23 |
| forma oferecida errada | 4 |
| livro do século XVI citado | 2 |

**A regra de leitura é dura com fala transcrita.** Em 9 dos 14 casos o descuido é de escrita de quem transcreveu ("atras", "obvio"). Contam como falsos porque o plano dizia assim, mas quem revisa uma tese pode querer vê-los. Por isso o programa continua a apontá-los.

### Depois da medida

Corrigi as causas que não deixam dúvida, cada uma com teste: "nem se quer mais controlar", "não suplica", "a ideologia que a legitima", "Caso é, que", "Além do que,", "vivos ou não apresentam-se" e outras. O programa também oferecia "autónoma", de Portugal, para "autonôma"; agora oferece "autônoma".

Nestes mesmos artigos saem 20 falsos e nenhum aviso certo. **Isso não é medida**, porque as correções foram feitas olhando os textos.

### O que aprendi

Três leituras deram 14,9%, 13,9% e 15,2%, cada uma depois de corrigir as causas da anterior. Cada sorteio traz causas novas, quase todas de um aviso só. **Corrigir caso a caso não baixa a taxa**, e não abro outra rodada desse tipo. O que protege o texto é outra coisa: esses avisos são só sugestões, e quem decide é o agente ou a pessoa.

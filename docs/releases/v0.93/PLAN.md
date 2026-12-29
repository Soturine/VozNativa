# v0.93: menos avisos falsos em artigo científico

## Por que esta rodada

Na v0.91 os avisos falsos ficaram em 6,1% no conjunto dos textos publicados, mas **em artigos científicos eram 10,3%**: 20 em 202 avisos, somadas as duas leituras. Trabalho acadêmico é o uso principal do VozNativa, então o limite de 8% tem de valer ali também.

## O que muda

Li de novo os avisos dos 630 artigos dos sete sorteios anteriores e tratei as causas pela estrutura do texto:

| Causa | Exemplo | O que o programa faz agora |
|---|---|---|
| fala de entrevistado dentro do artigo | "nós tinha um barco só […] (E7)" | cala os avisos de gramática no trecho seguido da marca de quem falou: "(E7)", "(Entrevistada 3)", "(Jandira, 54 anos)" |
| citação de livro antigo | "tão pouco satisfactoria a relação […] do numero" | cala os avisos de acento dentro das aspas |
| sigla explicada com uma palavra diferente | "Directory of…" e "Diretório of Open Access Journals (DOAJ)" | é o mesmo nome |
| "as" e "os" que são pronomes | "junta as folhas e as dispersa", "enquanto as dificulta" | não pede plural |
| sujeito que vem antes de "entre eles" | "as diferenças entre eles serão ressaltadas" | não pede "ressaltados"; era um defeito da v0.92 |
| tempo composto | "tenham associado os conceitos" | não pede "aos" |
| qualidade dada a uma coisa | "tornar relativas as medidas" | não pede "às" |
| palavra de outra língua | "so far", "praxis" | cala |

Nos artigos já lidos saem 17 avisos e nenhum entra. Nenhum dos 17 apontava descuido de quem escreveu o artigo. Em 120 mil parágrafos de fórum, sai só "So far, so good". **Nada disso é medida**: as correções foram feitas olhando esses textos.

### Tentado e não adotado

O adjetivo depois de "das", "nos" e "pelas" (N67) era visto em 102 de 400 erros plantados. Uma regra que olha se há outro nome antes acha mais plantados, mas em 5.711 textos publicados e 156 mil parágrafos de fórum **não achou nenhum caso real a mais**. Saiu: só servia para o erro que eu mesmo plantei.

## Conferência

Os textos são os 180 artigos do sorteio `eighth` de `scripts/v071_build_published_corpora.py` (SciELO Brasil, CC BY, 2026), nenhum repetido dos anteriores. O programa de coleta imprime só contagens, e nenhum texto foi aberto antes deste commit. `scripts/experiments/v071_published.py <saída> --eighth` passa o `diagnose` em tudo, com esta versão e com a v0.92. Leio todos os avisos.

É **falso** o aviso em que o texto está certo como está, ou em que o descuido existe mas a forma oferecida está errada. Grafia de Portugal e grafia de antes de 2009 não contam como falso quando o aviso diz a regra brasileira de hoje. **Descuido em fala transcrita conta como falso.** Caso duvidoso conta como falso.

### Critérios

1. No máximo **8%** de avisos falsos.
2. Correção automática errada: **zero**.
3. Nenhum tipo com dez avisos ou mais passa de **10%** de falsos.
4. Avisos da v0.92 que somem nesses textos: leio todos, e no máximo **um** podia ter ficado.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.92.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Se o critério 1, 2 ou 3 reprovar, há **uma** segunda tentativa, com os 180 artigos do sorteio `ninth`, depois de corrigidas as causas. Vale o número da segunda, e o da primeira fica escrito ao lado. Se reprovar de novo, os documentos dizem o número medido e a versão não promete nada.

## Segunda medida: texto sem revisão

Os números de avisos falsos vêm todos de texto publicado, que alguém já revisou. Falta saber quanto o programa erra em **texto que ninguém revisou**, que é o que as pessoas de fato colam nele.

**Método, escrito antes de sortear.** Passo o `diagnose` desta versão em 40.000 parágrafos do Stack Overflow em português, 10.000 de cada uma das quatro partes, sorteados com a semente 93. Dos avisos que saem, sorteio 300 com a mesma semente e leio todos, com a mesma regra de leitura da conferência. Os números vão por tipo.

**Não há limite a passar**: é a primeira vez que isso é medido. O número vai para a documentação como sair. As causas que eu corrigir depois não mudam o número.

Ressalva: as regras de escrita apressada (v0.87 a v0.92) foram feitas olhando partes desse mesmo fórum. O número pode ser melhor do que seria noutro tipo de rascunho.

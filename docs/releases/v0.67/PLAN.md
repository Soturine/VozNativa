# Plano da v0.67: "a policia chegou", "voce", "excessão", "atravez"

Aberta em 27/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O defeito

Nas 152 frases inventadas da v0.66, as que ainda passavam eram sobretudo palavras sem acento: "a policia chegou", "o publico aplaudiu", "tambem fui". Os erros de grafia mais comuns ("excessão", "atravez", "impecilho") também passavam. Um corretor ortográfico vê isso, mas quem usa a Skill num texto colado nem sempre tem um.

## A mudança

Tudo é **sugestão**: nada muda sozinho. As regras ficam em `voznativa/spelling.py`.

| Regra | Exemplo | Sugere |
|---|---|---|
| `missing_accent` | "policia", "voce", "votacao", "onibus" | "polícia", "você", "votação", "ônibus" |
| `misspelling` | "excessão", "atravez", "opnião", "tijela" | "exceção", "através", "opinião", "tigela" |

- **De onde vêm as palavras.** `missing_accent` usa a contagem de palavras que o programa já tem (`period_words_pt_br.json`): 11.248 formas que o português de hoje não tem sem o acento. `misspelling` é uma lista escrita à mão, com 930 grafias.
- **Palavra que existe sem o acento não é acusada**: "esta", "secretaria", "pais". Forma que também é verbo ("publica", "duvida", "critica") só é acusada depois de palavra que pede substantivo ("a noticia").
- **Ficam fora da lista** as formas do português europeu ("húmido"), as que o uso de hoje aceita e as marcas de fala ("muleque", "mermo", "drento").
- **O acordo de 2009** tirou o acento de "corticoide", "heroico", "ideia", "voo" e "proveem": a forma sem acento é a certa, e a regra não a acusa.
- **Silêncio** em nome próprio, nome de espécie, código, endereço, outra língua e texto antigo, em que "historia" e "policia" eram a grafia comum.
- Entre "gênero" e "género", o programa oferece a forma brasileira.
- Em registro informal, a falta de acento é tratada como variante, porque muita gente digita assim em conversa.

## Desenvolvimento

56.127 parágrafos dos projetos Wikimedia, de artigos e de páginas de conversa. Li amostras de 60 a 130 achados a cada versão da regra; na última, 78 de 80 estavam certos. Nos 6.928 textos publicados que o projeto já leu, a versão final aponta 250 faltas de acento e 26 erros de grafia. Li os 26 e uma amostra das faltas, e o que estava errado virou exceção ("loucas", "trocos", "ovoides", "proveem").

Aplicadas uma a uma em 3.194 lugares dos textos de desenvolvimento, as formas fazem o `compare` reprovar cinco vezes, todas dentro de citação.

**Quanto as regras veem.** Pus um descuido por vez em textos publicados corretos (`reach`): `missing_accent` vê 127 de 150, e `misspelling`, 113 de 150. O que não veem está quase todo em palavra que existe sem o acento, em verbo e em texto com grafia antiga por perto.

## Conferência

Depois deste commit, `v067_spelling.py` colhe parágrafos que tenham alguma palavra das duas listas, em arquivos da Wikipédia de 01/12/2026: artigos 1 a 105695 e 513713 a 1629224, e a segunda metade das páginas de conversa. Fica de fora toda página de que as rodadas v0.55 a v0.66 colheram algum trecho. `sample` sorteia, um por página, até **100** achados de cada tipo e fonte. Leio todos.

### Critérios

1. Cada tipo: no máximo **5%** de achados errados. O limite é mais duro que o das rodadas anteriores (10%), porque o tipo aparece muito mais. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`).
2. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação e de código, em pelo menos 1.700 formas.
3. Achado da versão anterior que some sem outro no lugar: **zero**.
4. Tempo do `diagnose`: no máximo **5%** a mais, na mediana de seis medidas, três em cada ordem.
5. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Um achado é errado quando a palavra estava certa ou quando a forma oferecida não serve ali. Palavra de outra língua ou de nome próprio conta como errada.

## Resultado da primeira tentativa: reprovou

30.000 parágrafos. Li 344 achados.

| Tipo | Páginas de conversa | Artigos | Total | Limite |
|---|---|---|---|---|
| `missing_accent` | 6 errados de 100 | 21 de 100 | **27 de 200 (13,5%)** | 5% |
| `misspelling` | 3 de 64 | 26 de 80 | **29 de 144 (20%)** | 5% |

O desenvolvimento tinha pouco texto de artigo, e foi ali que as regras erraram. As causas:

- **Grafia da época em título e citação**: "Illustração Portugueza", "defeza", "politica d'este reino".
- **Outra língua**: "El derecho de nacer", "motu proprio", "opinio juris", "home video", "radio edit".
- **Palavra que existe sem o acento** e que a contagem não tem: "rocas", "forcados", "tao", "daimio".
- **Nome próprio** em minúscula: "Paulo cesar", "xuxu".

Uma forma certa reprovava no `compare` fora de citação: "oje" virava "hoje", e o programa lia a palavra como data acrescentada. Nenhum achado antigo sumiu.

## Segunda tentativa: o que mudou

- 22 grafias saíram da lista, quase todas a escrita normal de antes de 1911 ("portugueza", "lage", "defeza"). Ficam 908.
- 77 formas sem acento que são palavras de verdade, nomes ou palavras de outra língua deixam de ser acusadas ("maracas", "lilas", "acude", "forcados"). Para achá-las, li a lista das formas acusadas no desenvolvimento e consultei um dicionário público de português, usado só como conferência: nada dele entra no programa.
- Silêncio com sinal de espanhol, italiano ou latim por perto, depois de "do francês", ao lado de palavra que o programa não conhece, e em palavra de grafia antiga com ano até 1939 no mesmo trecho.
- "Nossa historia" e "Seja benvindo" não são mais confundidos com nome de espécie.
- O `compare` passa a tratar erro de grafia da lista, corrigido, como a mesma palavra.

Nos textos da primeira tentativa, que agora são de desenvolvimento, li amostras novas a cada mudança. Na última, 114 de 120 achados em artigos e 98 de 100 em conversa estavam certos, e duas das palavras erradas ainda saíram depois ("regia", "bebes"). As regras veem 128 de 150 faltas de acento e 110 de 150 erros de grafia postos de propósito. O `diagnose` fica 3,4% mais lento que o da v0.66, na mediana de seis medidas.

**Os critérios não mudam.** Os textos novos vêm de `--split second`: os mesmos arquivos, só com as páginas de número ímpar, que a primeira tentativa não abriu.

## Resultado da segunda tentativa: reprovou, e a v0.67 fecha sem versão

Antes de ler, saíram do sorteio as páginas que a v0.58 e os artigos da v0.66 já tinham colhido: de 30.000 parágrafos ficaram 25.281. A exclusão automática não os via, porque a v0.58 guarda os números de página em outro formato.

| Tipo | Conversa | Artigos | Total | Limite |
|---|---|---|---|---|
| `missing_accent` | 3 errados de 100 | 11 de 100 | **14 de 200 (7%)** | 5% |
| `misspelling` | 2 de 65 | 6 de 50 | **8 de 115 (7%)** | 5% |

Os outros critérios passaram: das 3.150 formas aplicadas, o `compare` reprovou cinco, todas dentro de citação, e nenhum achado antigo sumiu. Não basta: o critério 1 decide, e as duas tentativas que o plano permitia foram usadas. Os dois tipos não entram no programa.

**O que errava.** Dos 22, 10 estão em linha de lista, campo de ficha ou título ("| estudio = …", "Revista de historia militar, nº 35", "L'ultimo campionato"). Os outros são frase de outra língua no meio do texto ("Soy un inconciente", "obiter dicta") e livro ou citação antigos ("a empreza do teatro"). A segunda tentativa corrigiu palavras uma a uma, e os textos novos trouxeram outras palavras com a mesma causa. Aumentar a lista de exceções não resolve.

**O que uma próxima rodada pode tentar.** Outra ideia, não a mesma com mais exceções: acusar só em texto corrido, e calar em linha de lista, ficha, título e citação. Contada nestes textos, essa ideia tiraria 10 dos 22 errados e 30 dos 293 certos, o que ainda não prova nada: precisa de textos que ninguém leu. O código fica nesta branch.

## O que isso não prova

- Quem leu os achados foi o agente que escreveu as regras; não houve revisão de outra pessoa.
- Os textos são da Wikipédia: artigos e páginas de conversa. Redação de escola, e-mail e rede social não foram medidos.
- As faltas de acento em palavra que existe sem ele ("esta", "e", "publica" como verbo) continuam passando, na maior parte.
- `misspelling` só conhece as grafias da lista.

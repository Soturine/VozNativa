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

43.502 parágrafos dos projetos Wikimedia, de artigos e de páginas de conversa. Li amostras de 60 a 130 achados a cada versão da regra; na última, 78 de 80 estavam certos. Nos 6.928 textos publicados que o projeto já leu, a versão final aponta 250 faltas de acento e 26 erros de grafia. Li os 26 e uma amostra das faltas, e o que estava errado virou exceção ("loucas", "trocos", "ovoides", "proveem").

Aplicadas uma a uma em 3.189 lugares dos textos de desenvolvimento, as formas fazem o `compare` reprovar cinco vezes, todas dentro de citação.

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

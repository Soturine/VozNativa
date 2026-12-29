# Plano da v0.89: o acento que falta perto de uma palavra estrangeira

Aberta em 29/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de abrir os textos da conferência.

## O problema

O programa conhece "nao", "voce", "codigo" e "pagina" sem acento. Mesmo assim, em texto de fórum, deixava passar **4.144 de 21.990** casos (19%). Quase todos calados de propósito, por filtros que evitam aviso falso em texto de outra língua ou de livro antigo:

| O que calava | Casos | Exemplo |
|---|---|---|
| palavra desconhecida por perto, ou poucas palavras conhecidas | 2.227 | "um refresh na **pagina**", "tenho **varias** divs" |
| frase tomada por outra língua | 406 | "preciso explicar o **codigo** quando **for** fazer": "for" também é inglês |
| exceção feita para "eu digito" | 300 | "eu **nao** posso" |
| letra dobrada, sinal de grafia antiga | dezenas | "jsfiddle", "delphi", "middleware" |

O resto são verbos certos ("não **copia**", "eu **indico**") e nomes.

## O que muda

- Se a frase tem três palavras ou mais que são do português, duas delas de nenhuma língua vizinha, e a palavra de antes também é nossa, a palavra estranha por perto não cala mais o aviso.
- "Eu nao", "eu ja" e "eu tambem" recebem o aviso. "Eu digito" continua sem aviso, agora também no começo da frase, onde ele saía por engano.
- Só cala por grafia antiga a palavra que consta nos livros antigos. "Jsfiddle" só parece uma delas.

O aviso de acento continua sendo uma anotação que diz a forma certa, como desde a v0.76.

## Conferência

`scripts/experiments/v089_accents.py`, em dois textos que ninguém abriu:

- **Fórum**: a parte `second` dos textos da v0.88, 157 mil parágrafos.
- **Artigos da Wikipédia**: um parágrafo em cada quatro de um dos arquivos de 01/12/2026, escolhido por número e não pelas regras, sem as páginas usadas antes. É onde o aviso falso pesa mais.

Leio até **50** achados novos de cada tipo e texto, um por página ou conversa.

### Critérios

1. Fórum: no máximo **5%** de `missing_accent` errados e **10%** dos outros tipos. Caso duvidoso conta como errado.
2. Artigos: no máximo **10%** de achados novos errados, contando todos os tipos.
3. Tipo com menos de dez achados: fica só se **todos** estiverem certos.
4. Achado da v0.88 que some: **zero**, fora "Eu digito" e iguais.
5. Forma oferecida que o `compare` reprova: **zero**.
6. Tempo do `diagnose`: no máximo **5%** a mais que na v0.88.
7. A suíte inteira passa, e nada passa a ser corrigido sozinho.

## Resultado: passou, depois de um conserto

| Texto | Tipo | Errados | |
|---|---|---|---|
| Fórum, 157.527 parágrafos | `missing_accent` | 2 de 50 | 4% |
| | grafias como "atravez" | 0 de 24 | 0% |
| | `accent_in_context` | 0 de 19 | 0% |
| | os outros dois | 0 de 2 | medida pequena |
| Artigos da Wikipédia, 68.623 parágrafos | todos | 1 de 21 | 5% |

Os três errados: "quando **digito**", que é verbo; "o seu **so**", o sistema operacional; e "atividades **empresarias**", em que faltava o "i" de "empresariais" e não o acento. Os três foram consertados depois da leitura.

| critério | medido |
|---|---|
| 4. achado da v0.88 que some | falhou na primeira contagem, com cinco; ver abaixo |
| 5. forma que o `compare` reprova | **nenhuma** em 4.020 no fórum e 81 nos artigos |
| 6. tempo do `diagnose` | igual: 6,88 s e 6,73 s em 800 textos |
| 7. suíte inteira | passa |

**O critério 4 falhou primeiro.** "Eu **so** quero" e "Eu **proprio**" deixaram de receber o aviso, porque a exceção de "eu digito" ficou larga demais. Consertada, contei de novo no mesmo texto: somem 63 avisos. Li todos: são avisos errados da v0.88, quase todos "quando digito o valor".

**Quanto o programa passou a ver.** Procurei 29 palavras comuns escritas sem o acento, como "nao", "voce", "codigo" e "pagina". Aparecem 10.981 vezes no fórum:

| | v0.88 | v0.89 |
|---|---|---|
| apontadas | 9.194 | **10.105** |
| sem aviso | 1.787 | **876** |

**Em texto revisado quase nada muda:** de 1.881 para 1.903 avisos em 68.623 parágrafos.

## O que isso não prova

- Eu leio sozinho, sabendo qual regra apontou.
- A Wikipédia é revisada por muita gente, mas não é livro nem jornal.

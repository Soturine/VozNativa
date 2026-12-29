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

## O que isso não prova

- Eu leio sozinho, sabendo qual regra apontou.
- A Wikipédia é revisada por muita gente, mas não é livro nem jornal.

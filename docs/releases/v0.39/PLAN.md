# Plano congelado da v0.39, frente C1: citação entre parágrafos no `compare`

Fixado em 25/12/2026, antes de abrir as fontes da conferência. O código congelado é o da `0.37.0rc1` (`main` `832bc1a`; a v0.38 não teve versão).

## O problema

O `compare` protege a citação que cabe num parágrafo. A que abre num parágrafo e fecha em outro não é protegida, e uma palavra trocada dentro dela passa em silêncio. A v0.28 tentou duas vezes protegê-la e reprovou, porque uma aspa esquecida tem a mesma forma.

Há um segundo defeito, medido agora no desenvolvimento: juntar os parágrafos de uma dessas citações, sem mudar palavra nenhuma, fazia o `compare` **reprovar** o texto por "valor perdido".

## A hipótese, e por que não é a da v0.28

A v0.28 decidia onde a citação termina e a tratava como valor protegido. Aqui nada é protegido. O `compare` procura as palavras da passagem no outro texto:

- **não estão lá, na mesma ordem:** faz uma pergunta ao revisor (`maybe_quotation_changed`), com o ponto em que a mudança começa;
- **estão lá, sem as aspas:** outra pergunta (`maybe_quotation_unmarked`);
- **estão lá, entre aspas:** os números, datas e falas de dentro continuam presentes, e a falta deles deixa de ser crítica.

A pergunta é sempre `major`, nunca `critical`: pede revisão e não reprova. Onde procurar vem de `across_paragraphs`, que a v0.29 já conferiu no PROOFREAD.

Junto entra um caso igual em prosa: pôr aspas em "pagou 30 reais", sem mudar palavra, deixa de contar como "30 reais" perdido.

## Conjuntos

| Papel | Conjunto |
|---|---|
| Desenvolvimento | os oito conjuntos dirigidos até a v0.29, `source-random` e `news-seventeenth` |
| Conferência dirigida | `cross-voices-3` (100, Global Voices) e `cross-source-3` (100, Wikisource) |
| Conferência por sorteio | `source-random-2` (120 obras do Wikisource) |

A regra de coleta está em `scripts/v039_build_conference_corpora.py`, no mesmo commit. **Leitura antes da medida:** `v027_quotes.py list` lista as passagens; leio cada uma e registro as que não são citação, com o hash da lista. A que me deixar em dúvida vai marcada à parte, e publico a conta também sem elas.

## Critérios

Uma vez, código congelado contra o novo, somando os três conjuntos.

1. **Mudança dentro da citação:** palavra apagada, palavra trocada, número, acento, vírgula e aspas tiradas são apontados em 90% ou mais dos casos, cada tipo por si (`v027_quotes.py measure`; tipo com menos de 20 casos é publicado sem decidir).
2. **Texto que não mudou por dentro:** mesma passagem, ou prosa vizinha alterada, gera pergunta em 2% ou menos.
3. **Juntar os parágrafos:** o `compare` reprova em 10% ou menos dos casos, e nunca mais do que o código congelado.
4. **Prosa:** uma palavra apagada fora de citação e fora de passagem listada gera pergunta em 2% ou menos no conjunto sorteado (`v039_prose.py`). Leio cada uma, nos três.
5. **Nada além disso muda:** todo alerta que o código congelado dá continua, com a mesma gravidade, salvo a "falta" dos valores que continuam no texto.
6. **R9:** nenhuma linha perdida nos três conjuntos novos e em dez já lidos.

As passagens com aspa esquecida passam a gerar pergunta quando a prosa delas muda. É consequência aceita, e publico quantas são.

**Falhou um, a mudança sai.** No máximo duas tentativas, a segunda só com conjuntos novos e plano novo.

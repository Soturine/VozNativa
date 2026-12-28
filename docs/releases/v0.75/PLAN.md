# Plano da v0.75: "sua mensagens", "embora ele é", "bastante pessoas"

Aberta em 28/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O defeito

Continuação das 112 frases da [v0.74](../v0.74/PLAN.md). Contei as que ainda passavam em 573 mil trechos já lidos e fiquei com as que têm resposta certa na própria frase:

| Tipo | Exemplo | Sugestão |
|---|---|---|
| `owner_number` | "li sua mensagens" | suas |
| `subjunctive` | "embora ele é novo", "talvez ela vai", "caso existe" | seja, vá, exista |
| `bastante_plural` | "vieram bastante pessoas" | bastantes |
| `thousand_gender` | "as milhares de cartas" | os |
| `ha_time`, já existente | "estou aqui a quatro anos" | há |
| `misspelling`, já existente | "juíz", "ítens", "infelismente", "simplismente", "infrigir" | juiz, itens, infelizmente… (91 formas novas) |
| `connective`, já existente | "é uma perca de tempo" | perda |

O programa não avisa em "não acho que está certo" nem em "isso sugere que é tarde": ali o indicativo é aceito. Também cala quando o verbo no plural pediria dois consertos ("embora os cavalos pode"): avisa, sem oferecer forma.

Tudo entra como **sugestão**; nada passa a ser corrigido sozinho.

O `compare` perguntava se o tempo do verbo tinha mudado quando "embora ele é" virava "embora ele seja". Agora aceita essa troca, e só ela.

## Desenvolvimento

Li, nos trechos já lidos, todos os achados de quatro dos cinco primeiros tipos (cerca de 300) e 130 dos 304 de `owner_number`. Os falsos vinham de poucas causas, já corrigidas: "para que é que serve", "a data precisa", "embora há poucas horas", "um desejo que pode", "limita o trabalho extra a 360 horas". Das 653 formas aplicadas, o `compare` só reprovou as de dentro de aspas e perguntou em 4.

## Conferência

Depois deste commit, `v075_concord.py collect --split conf` colhe parágrafos em um terço das páginas (número divisível por três) de seis arquivos de artigos e dos dois de conversa da Wikipédia de 01/12/2026. As próprias regras escolhem os parágrafos, mais um em cada 300 ao acaso. Fica de fora toda página de que alguma rodada guardou trecho, a v0.74 inclusive.

Leio até **50** achados de cada tipo e fonte, um por página; de palavra escrita errada, no máximo três da mesma. Dos tipos que já existiam, só o que a v0.74 não dizia.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`). Caso duvidoso conta como errado.
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos, e a página das regras diz que a medida é pequena. Tipo sem nenhum achado: sai.
3. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação, em pelo menos 1.000 formas (`--split forms`, que ninguém lê, somado às conferências se faltar).
4. Achado da v0.74 que some sem outro no lugar: **zero**.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.74, na mediana de seis medidas, três em cada ordem. O do `compare`: também 5%.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

## O que isso não prova

A leitura é de quem escreveu as regras, não de um revisor de fora. Wikipédia não é redação de escola nem e-mail de trabalho.

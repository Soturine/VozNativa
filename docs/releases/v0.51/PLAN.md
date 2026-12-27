# Plano da v0.51: o "não" que saiu com o trecho cortado

Aberta em 26/12/2026, logo depois da v0.50, por ordem permanente do mantenedor.

## O defeito

A pessoa pede um resumo, recebe um texto certo, e o `compare` o reprova por causa de um "não", um "pode" ou um "devido a". Nos 819 resumos e e-mails das conferências da v0.47 à v0.50, 219 reprovaram; em 77, só por isso. Li 34 desses 77: um ou dois apontavam uma mudança discutível, e os outros eram falsos.

A causa é o jeito de contar. Um resumo junta frases e deixa trechos de fora, e o `compare` conta essas palavras frase a frase. O "não" da frase vizinha parece acrescentado, e o "devido a problemas de saúde" que o resumo cortou parece perdido. Quem recebe "REPROVADO" num texto certo conserta o que não está errado ou deixa de confiar no aviso.

A [v0.47](../v0.47/PLAN.md) resolveu o mesmo para valores e nomes e deixou esta parte de fora.

## A regra

Só com corte pedido (`--shorten-request`), e só para falhas de negação, de modo ("pode", "deve") e de causa. Para cada palavra dessas, vale **a que ela se refere**, as primeiras palavras de conteúdo depois dela:

- **veio de outra frase** do original, dita da mesma coisa, ou **saiu com o que qualificava**: vira pergunta;
- **o que ela qualificava ficou, sem ela** ("não pode viajar" → "pode viajar"), ou ela foi posta onde o original não a tem: continua como falha;
- "a previsão é que chova", "provavelmente choverá" e "deve chover" dizem o mesmo. "Deve" e "pode", não;
- a causa pode sair sozinha, porque o resumo só diz menos. Se entrou uma concessão ("porque" → "embora"), continua como falha.

Uma palavra do original responde por uma só do texto.

**Palavras parecidas.** Em 3.865 textos entregues, houve uma inversão que o `compare` não viu: "vai de encontro ao entendimento" (contraria) virou "vai ao encontro do entendimento" (concorda). Passa a haver um aviso para 17 pares como esse ("ratificar" e "retificar", "iminente" e "eminente", "mandato" e "mandado"), com ou sem corte. Ele só pede para conferir, porque às vezes a troca é a correção certa.

## Desenvolvimento

668 textos encurtados, com uma palavra de sentido trocada em cada alteração, e 149 textos em que um modelo inverteu uma afirmação com redação própria:

| | antiga | nova |
|---|---|---|
| textos reprovados (668) | 178 | 144 |
| reprovado só na nova | — | 0 |
| alterações pegas (3.209) | 1.836 | escapam 10 (0,5%) |
| das escritas pelo modelo (149) | 43 | escapa 1 |
| sem pedido de corte (1.511 textos, 8.543 alterações) | 774 | 774, nenhuma perdida |

Li as 53 falhas que viraram pergunta numa versão anterior da regra, e nenhuma escondia mudança de sentido. O aviso de palavras parecidas disparou em 4 dos 3.865 textos: o erro real e três correções certas.

Uma alteração "escapa" quando a antiga acusa algo por causa dela e a nova não acusa nada. Nenhuma das duas pega tudo: 43% das alterações não fazem a antiga acusar nada de novo, e isso não muda aqui.

**O custo.** Em outros 48 textos alterados, a antiga reprovava por um alarme falso que já estava lá sem a alteração, e a nova só pede para conferir. Não era acerto, mas o texto errado parava ali. O número da conferência vai para a auditoria.

## Conferência

Depois deste commit, `v051_moved_words.py draw` sorteia 160 notícias que nenhuma rodada usou (contadas antes: 198), e uma sessão real da Skill publicada (`0.50.0rc1`) escreve um resumo e um e-mail de cada uma, com oito pedidos inéditos: 320 textos. O `compare` das duas versões lê os que ficaram mais curtos que a notícia. Um modelo inverte uma afirmação em 150 deles. Sessão que o host não rodou é refeita.

### Critérios

1. Textos reprovados com corte pedido: no máximo **90%** da antiga. Se a antiga reprovar menos de 30, não há o que provar, e reprova.
2. Texto reprovado só na nova: **nenhum**.
3. Alterações que a antiga acusa e a nova não: no máximo **1,5%** das mecânicas e no máximo **3** das escritas pelo modelo.
4. Sem pedido de corte: **nenhum** texto deixa de ser reprovado, e **nenhuma** alteração se perde.
5. Leio cada falha que virou pergunta. As que escondem mudança de sentido: no máximo **5%**, e nenhuma negação invertida.
6. Palavras parecidas: em cada texto entregue ou notícia com uma palavra da lista, troco-a pelo par; o aviso aparece em pelo menos **90%**. Nos textos como a Skill os entregou, aparece em no máximo **2%**.
7. Tempo: no máximo **15%** mais lento, pelo melhor de cinco rodadas alternadas.

Se um critério falhar, a mudança sai ou tem uma segunda tentativa, com textos novos.

## Resultado (`e468ad8`): passou

320 sessões, 319 com texto entregue; 232 ficaram mais curtos que a notícia.

| critério | antiga | nova | limite | |
|---|---|---|---|---|
| 1. textos reprovados (232) | 49 | 44 | ≤ 44 | passou, no limite |
| 2. reprovado só na nova | — | 0 | 0 | passou |
| 3. alterações mecânicas acusadas pela antiga (819) | — | escapam 0 | ≤ 1,5% | passou |
| 3. alterações escritas pelo modelo (51 de 150) | — | escapam 3 | ≤ 3 | passou, no limite |
| 4. sem pedido de corte (319 textos, 1.819 alterações) | 232 | 232, nenhuma perdida | iguais | passou |
| 5. falhas que viraram pergunta e escondem mudança (13) | — | 0 | ≤ 5% | passou |
| 6. palavra trocada pela parecida (49) | — | 46 apontadas (94%) | ≥ 90% | passou |
| 6. aviso nos textos entregues (319) | — | 0 | ≤ 2% | passou |
| 7. tempo, melhor de cinco | 11,3 s | 12,6 s (11% a mais) | ≤ 15% a mais | passou |

As três que escaparam continuam em CONFERIR, mas sem falha:

- "o aumento está ligado à flexibilização" → "não tem relação com a flexibilização". **É uma perda real da regra**: ela deixa a causa sair sozinha e não repara que entrou uma negação da própria ligação.
- "nega que a liberação influencie os votos" → "admite". A antiga acusava o "não" de outra frase.
- "demonstrou uma quebra na expectativa" → "manteve a expectativa". A antiga acusava a palavra "demonstrou".

Em outros 10 textos alterados, a antiga reprovava por um alarme falso que já estava lá, e a nova só pede para conferir.

O script do critério 6, `v051_lookalikes.py`, foi escrito depois do congelamento, com o que o critério já dizia. As três trocas perdidas são "caças" (aviões) por "cassação", que não faz sentido.

## O que isso não prova

- Que o resumo é bom, ou que não há mais falha falsa em resumo. A maior parte das que sobram é de número, nome e citação.
- São só notícias, e um único modelo conduz as sessões.
- Quem lê as falhas é quem escreveu a regra.

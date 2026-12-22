# Plano congelado da v0.18 (K2)

Fixado antes da primeira medida no quinto conjunto de conferência e antes de qualquer correção. O commit deste plano é o **código congelado**: uma worktree nesse commit mede o estado de partida com o mesmo script (`scripts/experiments/v018_conference.py`).

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento (já lidos) | `fire-trial`, `news`, `literary`, `science` (2024), `news-fresh`, `science-2023`, `news-third`, `science-2022`, `news-fourth`, `science-2021` |
| Conferência (nunca lidos) | `news-fifth` e `science-2020`, escolhidos por regra em `f16b6d6` antes de qualquer texto ser baixado |

O conjunto de conferência é um holdout novo escolhido pela própria equipe, não o holdout independente da 1.0.

## Mudanças

Todas são desenvolvidas só nos corpora de desenvolvimento, com teste vermelho antes da correção.

**K3, diagnóstico (concordância de plural).** Os casos vêm dos falsos alarmes lidos na conferência da v0.17. Nenhuma lista de substantivos ou de verbos: grafia, posição ou classe fechada.
- um determinante escrito todo em maiúsculas diante de palavra que não está em maiúsculas é sigla ("SUAS alterou": Sistema Único de Assistência Social). Um título todo em maiúsculas já não era sinalizado;
- advérbio depois de determinante:
  - por terminação: -mente com radical de quatro letras ou mais ("dos aproximadamente"). O radical curto protege substantivos como "semente";
  - por classe fechada: os advérbios de lugar ("todos acima", "todos ali"), somados à lista de advérbios que o diagnóstico já tem;
- termo composto sem hífen: palavra singular seguida, sem pontuação, de palavra plural do outro gênero ("os conta próprias", "os guarda costas"). Determinante e palavra plural de gêneros diferentes não concordam entre si, então a marca de plural está no segundo elemento do composto. O erro injetado ("as casa novas") e o deslize comum ("os tema das aulas") ficam fora: gênero igual, ou palavra gramatical depois.

**K4, planner (tríade).** Nos rótulos das conferências da v0.15, da v0.16 e da v0.17, a tríade foi proposta 40 vezes em texto científico, e só 2 eram `justified`. Quase sempre eram listas reais de termos técnicos ("cicatrização, neovascularização e infiltração linfocitária", "prevenção, mitigação e preparação"). O sufixo abstrato (-ção, -dade, -mento) não distingue a fórmula da lista; a palavra avaliativa distingue:
- um item conta como vago quando é adjetivo avaliativo (a lista que o catálogo já tem) ou substantivo de qualidade da mesma família, numa lista nova do catálogo ("eficiência", "agilidade", "inovação", "transparência");
- a tríade precisa de dois itens vagos, como antes, mas o sufixo abstrato deixa de contar sozinho.

Perda aceita e registrada: tríade de abstratos sem palavra avaliativa ("foco, propósito e alinhamento") deixa de ser apontada.

O roteador e a regra P3 do planner não mudam.

## Critérios no desenvolvimento

- Erros injetados: nenhum tipo cai em nenhum corpus de desenvolvimento.
- Sinais em texto publicado: os deslizes reais lidos da v0.13 à v0.17 continuam sinalizados; os falsos alarmes visados somem ("SUAS" quatro vezes, "dos aproximadamente", "todos acima", "os conta próprias").
- Planner nas discussões científicas com rótulos (2024, v0.15; 2022, v0.16; 2021, v0.17): a fração `unjustified` + `meaning_risk` cai; reporto toda frase `justified` que deixar de ser proposta. Em 2023, sem rótulos, leio as frases que saírem.
- Tríades que deixam de ser apontadas em `fire-trial`, `news`, `news-fresh`, `news-third` e `news-fourth`: leio cada uma e reporto quantas eram fórmula real.
- Suíte completa e campanha offline (R9) nos dez corpora sem linha perdida.

## Conferência (K5): uma vez, código congelado contra o novo

Roda depois de K3 e K4 fechados e commitados. Nenhum ajuste depois dela: uma correção feita com base na conferência faz o conjunto virar desenvolvimento, e a mudança fica registrada como não conferida.

1. **Erros injetados** (semente 18): por tipo, contagem do novo contra o congelado. Aceita se nenhum tipo cair.
2. **Sinais em texto publicado:** leio cada sinal dos dois códigos e classifico como deslize real ou falso alarme. Aceita se o novo não perder nenhum deslize real que o congelado pega e se os falsos alarmes não aumentarem.
3. **Gênero:** sem mudança esperada; reporto as contagens dos dois códigos.
4. **Planner** em `science-2020`: leio as frases que cada código editaria sem pedido, com a rubrica do F3 da v0.15 (`justified`, `debatable`, `unjustified`, `meaning_risk`). Aceita se a fração `unjustified` + `meaning_risk` do novo for menor que a do congelado e se nenhuma frase `justified` deixar de ser proposta só pela mudança da tríade. A leitura é feita por modelo, não por pessoa: é descritiva e não sustenta afirmação de qualidade.
5. **Tríades em `news-fifth`** que o novo deixa de apontar: leio cada uma. Aceita se nenhuma for uma fórmula real que um revisor pediria para desfazer.
6. **Campanha offline (R9)** nos dois corpora novos, com o código novo: nenhuma linha perdida.

Uma mudança que falhar no seu critério é revertida antes do merge ou fica registrada como limite, com os dados.

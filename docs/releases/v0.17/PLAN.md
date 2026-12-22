# Plano congelado da v0.17 (K2)

Fixado antes da primeira medida no quarto conjunto de conferência e antes de qualquer correção. O commit deste plano é o **código congelado**: uma worktree nesse commit mede o estado de partida com o mesmo script (`scripts/experiments/v017_conference.py`).

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento (já lidos) | `fire-trial`, `news`, `literary`, `science` (2024), `news-fresh`, `science-2023`, `news-third`, `science-2022` |
| Conferência (nunca lidos) | `news-fourth` e `science-2021`, escolhidos por regra em `1ce2513` antes de qualquer texto ser baixado |

O conjunto de conferência é um holdout novo escolhido pela própria equipe, não o holdout independente da 1.0.

## Mudanças

Todas são desenvolvidas só nos corpora de desenvolvimento, com teste vermelho antes da correção. Nenhuma lista de substantivos ou de verbos: classe de palavra, grafia, posição ou repetição no texto.

**K3, diagnóstico (concordância de plural).** Os casos vêm dos falsos alarmes lidos na conferência da v0.16:
- uma palavra com maiúscula depois da primeira letra é sigla ou marca, não substantivo comum ("as eSF");
- uma palavra seguida de outra com grafia estrangeira (k, w, y, "th") é modificador de um termo estrangeiro composto ("dos serial killers");
- o imperfeito com hiato acentuado (-ía, -íam: "instruía", "caía", "possuía") é verbo. O substantivo "baía" tem a mesma terminação, e "as baía" deixa de ser sinalizado: é um acerto perdido aceito e registrado;
- "os"/"as" depois de "e", "ou" ou "nem", quando um "os"/"as" de três ou quatro palavras antes foi lido como pronome, é o mesmo pronome coordenado ("que os oprime e os explora").

**K4, planner (cadeia nominal).** Na conferência da v0.16, a cadeia nominal foi o motivo que mais errou (17 de 22 propostas `unjustified`), sempre em texto científico que o roteador deixa em `unknown`. A mudança não depende do gênero:
- "N de N" sem artigo é um substantivo composto ("instrumento de avaliação", "aquisição de conhecimento"). Só "N do/da/dos/das N" é cadeia ("implementação da validação");
- uma cadeia que aparece duas ou mais vezes no mesmo texto é um termo daquele texto. Trocá-la numa frase quebraria a consistência que o próprio plano exige.

O roteador não muda. Abster-se por gênero `unknown` em texto longo foi considerado e descartado: o mesmo `unknown` cobre ofícios e textos corporativos, que são o alvo da cadeia nominal.

## Critérios no desenvolvimento

- Erros injetados: nenhum tipo cai em nenhum corpus de desenvolvimento.
- Sinais em texto publicado: os deslizes reais lidos na v0.13, na v0.15 e na v0.16 continuam sinalizados; os falsos alarmes visados somem.
- Planner nas discussões científicas de 2022, com os rótulos da v0.16: as propostas de cadeia nominal `unjustified` caem e nenhuma `justified` some.
- Cadeias nominais que deixam de ser apontadas em `fire-trial`, `news`, `news-fresh` e `news-third`: leio cada uma e reporto quantas eram problema real.
- Suíte completa e campanha offline (R9) nos oito corpora sem linha perdida.

## Conferência (K5): uma vez, código congelado contra o novo

Roda depois de K3 e K4 fechados e commitados. Nenhum ajuste depois dela: uma correção feita com base na conferência faz o conjunto virar desenvolvimento, e a mudança fica registrada como não conferida.

1. **Erros injetados** (semente 18): por tipo, contagem do novo contra o congelado. Aceita se nenhum tipo cair.
2. **Sinais em texto publicado:** leio cada sinal dos dois códigos e classifico como deslize real ou falso alarme. Aceita se o novo não perder nenhum deslize real que o congelado pega e se os falsos alarmes não aumentarem.
3. **Gênero:** sem mudança esperada; reporto as contagens dos dois códigos.
4. **Planner** em `science-2021`: leio as frases que cada código editaria sem pedido, com a rubrica do F3 da v0.15 (`justified`, `debatable`, `unjustified`, `meaning_risk`). Aceita se a fração `unjustified` + `meaning_risk` do novo for menor que a do congelado e se nenhuma frase `justified` deixar de ser proposta só pela mudança de cadeia nominal. A leitura é feita por modelo, não por pessoa: é descritiva e não sustenta afirmação de qualidade.
5. **Cadeias nominais em `news-fourth`** que o novo deixa de apontar: leio cada uma. Aceita se nenhuma for um problema real de clareza que um revisor pediria para desfazer.
6. **Campanha offline (R9)** nos dois corpora novos, com o código novo: nenhuma linha perdida.

Uma mudança que falhar no seu critério é revertida antes do merge ou fica registrada como limite, com os dados.

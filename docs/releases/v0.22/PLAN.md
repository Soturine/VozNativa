# Plano congelado da v0.22 (P2)

Este plano foi fixado antes da primeira medida no nono conjunto de conferência e antes de qualquer correção. O commit deste plano é o **código congelado**: uma worktree nesse commit mede o estado de partida com o mesmo script (`scripts/experiments/v022_conference.py`) que mede o código novo.

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento (já lidos) | os dezesseis da v0.21, mais `news-eighth`, `science-2017` e o estrato histórico (`history`) |
| Conferência (nunca lidos) | `news-ninth` e `science-2016`, escolhidos por regra em `33f0ef7`, antes de qualquer texto ser baixado |

O conjunto de conferência é um holdout novo, escolhido pela própria equipe. Não é o holdout independente da 1.0.

## Varredura prévia (desenvolvimento)

Fiz a varredura antes de qualquer correção, para escolher o sinal de cada mudança.

**Crase antes de palavra em -ar/-er/-ir.** Em todos os corpora de desenvolvimento, a regra dispara em:
- **deslizes reais:** "à partir" (3 vezes, já tratado à parte) e "à retrogradar";
- **falsos alarmes:**
  - adjetivo antes de substantivo feminino: "à regular participação" e "à singular moléstia";
  - nome próprio: "à Guiomar" (3 vezes).

**Clítico depois de "e".** Os 5 sinais de concordância logo depois de "e os"/"e as" em texto publicado são todos clíticos:
- "e os coloca na";
- "e as transforma em";
- "e as reúne na";
- "e os acompanha ao";
- "e as emprega em".

Nenhum é deslize real. Nos cinco, o verbo vem seguido de preposição de complemento.

## Mudanças

As duas mudanças são desenvolvidas só nos corpora de desenvolvimento, com teste vermelho antes da correção. No máximo duas tentativas para cada uma.

**P3, crase.** Depois de "à", a palavra em -ar/-er/-ir deixa de ser lida como infinitivo em dois casos:
- **nome próprio:** começa com maiúscula no meio da frase ("à Guiomar");
- **adjetivo:** a palavra seguinte, sem pontuação no meio, é um substantivo feminino pela grafia (-a, -ção, -são, -dade, -gem, -ude, -ice, -ie, -ez, -ise), como em "à regular participação" e "à singular moléstia". Crase antes de adjetivo só existe se o substantivo for feminino.

Ficam fora:
- "à partir", que continua sendo erro;
- o infinitivo seguido de artigo, pronome ou preposição ("à retrogradar á condição", "começou à usar o carro").

Perda aceita: um infinitivo com crase seguido direto de substantivo feminino sem artigo ("à estudar matemática") deixa de ser apontado.

**P4, clítico depois de coordenação.** Um "os"/"as" logo depois de "e", "mas" ou "ou" é o pronome quando:
- a palavra seguinte termina em -a ou -e e não tem sufixo nominal;
- logo depois dela vem uma preposição de complemento: em, na, no, nas, nos, ao, aos, à, às, a, para, com, como, sobre, por, pela, pelo, pelas, pelos.

"de", "da", "do", "das" e "dos" ficam fora, porque o genitivo é típico de substantivo ("e as casa da praia" continua erro).

Perda aceita: um erro real nessa posição exata ("e as casa na praia") deixa de ser apontado.

## Critérios no desenvolvimento

- **Erros injetados:** nenhum tipo cai em nenhum corpus de desenvolvimento.
- **Sinais em texto publicado:** os falsos alarmes visados somem. Leio e reporto todo outro sinal que sumir. Os deslizes reais lidos da v0.13 à v0.21 continuam sinalizados ("à partir", "à retrogradar").
- **Planner:** reporto qualquer diferença.
- **Suíte e R9:** a suíte completa passa, e o R9 não perde linha em nenhum corpus de desenvolvimento.

## Conferência (P5): uma vez, código congelado contra o novo

Roda depois de P3 e P4 fechados e commitados, com o código novo fixado numa worktree. Nenhum ajuste depois dela: uma correção feita com base na conferência faz o conjunto virar desenvolvimento, e a mudança fica registrada como não conferida.

1. **Erros injetados** (semente 18): contagem por tipo, código novo contra congelado. Aceita se nenhum tipo cair.
2. **Sinais em texto publicado:** leio cada sinal dos dois códigos e classifico como deslize real ou falso alarme. Aceita se o novo não perder nenhum deslize real que o congelado pega e se os falsos alarmes não aumentarem.
3. **Gênero:** sem mudança esperada; reporto as contagens.
4. **Planner em `science-2016`:** se as frases mudarem, leio as diferenças com a rubrica do F3 da v0.15.
5. **Padrões novos:** reporto se o nono conjunto tem cada padrão; o que não tiver fica conferido só no desenvolvimento.
6. **R9** nos dois corpora novos, com o código novo: nenhuma linha perdida.

## Parada

Depois da conferência, a rodada fecha: candidata se as mudanças passarem, sem abrir a v0.23 automaticamente.

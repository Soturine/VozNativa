# Plano congelado da v0.21 (N2)

Este plano foi fixado antes da primeira medida no oitavo conjunto de conferência e antes de qualquer correção. O commit deste plano é o **código congelado**: uma worktree nesse commit mede o estado de partida com o mesmo script (`scripts/experiments/v021_conference.py`) que mede o código novo.

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento (já lidos) | `fire-trial`, `news`, `literary`, `science` (2024), `news-fresh`, `science-2023`, `news-third`, `science-2022`, `news-fourth`, `science-2021`, `news-fifth`, `science-2020`, `news-sixth`, `science-2019`, `news-seventh`, `science-2018` e o estrato histórico (`history`, 28 discursos) |
| Conferência (nunca lidos) | `news-eighth` e `science-2017`, escolhidos por regra em `e724427`, antes de qualquer texto ser baixado |

O conjunto de conferência é um holdout novo, escolhido pela própria equipe. Não é o holdout independente da 1.0.

## Mudança

A mudança é desenvolvida só nos corpora de desenvolvimento, com teste vermelho antes da correção. No máximo duas tentativas, como manda o mandato.

**N3, diagnóstico (concordância de plural): clítico antes de verbo com sufixo verbal.** A conferência da v0.20 achou "a superação das dificuldades da amamentação as qualifica como boa mãe". Aqui "as" é o pronome objeto e "qualifica" é o verbo. A terminação em -a sozinha não basta, porque "as casa" é erro real. A condição registrada na v0.20 foi usar um sinal que não seja só a terminação.

O sinal é morfológico: os sufixos verbais derivacionais **-ificar** e **-izar** na 3ª pessoa do singular, sem acento: -ifica, -ificou, -iza, -izou ("qualifica", "identifica", "localiza", "utilizou"). Os adjetivos e substantivos com essa grafia levam acento ("magnífica", "específica") ou não terminam assim.

Ficam fora:
- -ica, -iça e outras terminações em -a ("as técnica", "as música" continuam sinalizados);
- "os"/"as" depois de preposição ou artigo contraído ("das", "pelas"): ali é artigo, e a regra do clítico já exclui essa posição.

Perda aceita: um substantivo raro em -iza sem acento depois de "as" ("as baliza") deixa de ser apontado.

Varredura prévia em todos os corpora de desenvolvimento: "os"/"as" antes de -ifica/-iza aparece 4 vezes, todas como clítico ("os identifica", "os realizou", "as localiza", "as qualifica"). Só a última é sinalizada hoje.

## Critérios no desenvolvimento

- **Erros injetados:** nenhum tipo cai em nenhum dos dezesseis corpora de desenvolvimento nem no estrato histórico.
- **Sinais em texto publicado:** o falso alarme visado ("as qualifica") some. Leio e reporto todo outro sinal que sumir. Os deslizes reais lidos da v0.13 à v0.20 continuam sinalizados.
- **Planner:** sem mudança esperada; reporto qualquer diferença.
- **Suíte e R9:** a suíte completa passa, e a campanha offline (R9) não perde linha em nenhum corpus de desenvolvimento.

## Conferência (N4): uma vez, código congelado contra o novo

Roda depois de N3 fechado e commitado, com o código novo fixado numa worktree. Nenhum ajuste depois dela: uma correção feita com base na conferência faz o conjunto virar desenvolvimento, e a mudança fica registrada como não conferida.

1. **Erros injetados** (semente 18): contagem por tipo, código novo contra congelado. Aceita se nenhum tipo cair.
2. **Sinais em texto publicado:** leio cada sinal dos dois códigos e classifico como deslize real ou falso alarme. Aceita se o novo não perder nenhum deslize real que o congelado pega e se os falsos alarmes não aumentarem.
3. **Gênero:** sem mudança esperada; reporto as contagens dos dois códigos.
4. **Planner em `science-2017`:** sem mudança esperada. Se as frases mudarem, leio as diferenças com a rubrica do F3 da v0.15.
5. **Padrão novo:** reporto se o oitavo conjunto tem o padrão. Se não tiver, a regra fica registrada como conferida só no desenvolvimento.
6. **Campanha offline (R9)** nos dois corpora novos, com o código novo: nenhuma linha perdida.

Uma mudança que falhar no seu critério é revertida antes do merge ou fica registrada como limite, com os dados.

## Parada

Depois da conferência, a rodada fecha: candidata se a mudança passar, sem abrir a v0.22 automaticamente por um caso isolado.

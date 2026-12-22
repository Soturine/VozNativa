# Auditoria da v0.19

Esta rodada trata os padrões novos que a conferência da v0.18 deixou registrados. O plano foi congelado em `78cb2eb`, antes da primeira medida no sexto conjunto de conferência; o mesmo commit é o código congelado. Toda a evidência bruta (frases dos corpora, campanhas, registros) fica fora do repositório, em `../v012-integral-evidence/v019-*`, com selo de hashes.

## L1 — sexto conjunto de conferência

A regra foi commitada em `2309eba`, antes de qualquer texto ser baixado. Os manifestos estão em `evals/v019/` (`d93c0d8`).

| Corpus | Fonte e regra | Itens | Sobreposição com conjuntos anteriores |
|---|---|---|---|
| `news-sixth` | Wikinotícias, `Categoria:Brasil`, semente 7, depois das 600 páginas da 0.13 à 0.18 | 120 | 0 páginas |
| `science-2019` | SciELO, janela de 2019, semente 11 | 120 | 0 pids, 0 DOIs |

É um holdout novo, mas escolhido pela própria equipe. Não é o holdout independente da 1.0.

## L3 — diagnóstico (concordância de plural)

Cinco regras entram em `361d32b`. Todas usam grafia, posição ou classe fechada, nunca lista de substantivos ou de verbos:
- **clítico antes de verbo em -em.** Um "os"/"as" que não vem depois de preposição, diante de palavra em -em, é o pronome ("ao receberem as doses, as utilizem", "os fazem lembrar"). Ficam fora:
  - as palavras em -gem;
  - os substantivos em -em que o diagnóstico já lista;
  - as palavras com sufixo nominal;
  - as palavras de menos de cinco letras;
- **modificador de composto inglês.** A palavra seguinte tem um plural que nenhuma palavra portuguesa tem: consoante diferente de "n" antes do "s" final ("as big techs");
- **advérbio de tempo.** Entra na classe fechada de palavras que não são substantivo ("Esses agora"). "tarde" e "logo" ficam fora porque também são substantivos;
- **"todos" como objeto.** "todos"/"todas" logo depois de "a" ou "para" são o pronome ("a todos trouxe");
- **escrita inclusiva e "sob".** Um determinante colado por barra à palavra anterior é desinência ("estagiárias/os"), e "sob" é preposição.

## L4 — repetição

Uma série de três ou mais ocorrências da mesma palavra é deliberada: uma mensagem de teste citada, um coro, uma onomatopeia. Deixa de ser sinalizada. A palavra dobrada ("leu leu") continua sendo erro formal.

## Qualificação no desenvolvimento

O código congelado e o novo foram medidos nos doze corpora já lidos (`v019-dev-frozen`, `v019-dev-new`):
- **Erros injetados:** nenhum tipo caiu em nenhum corpus.
- **Falsos alarmes visados:** todos somem: "as utilizem", "as big", "Esses agora", "todos trouxe", "os sob" e "teste teste" (quatro vezes).
- **Sete sinais a mais somem pelas mesmas regras.** Li cada um, e todos eram falsos alarmes:
  - "a todas posso aplicar" (três vezes, num romance) e "a todas cinge" (num poema): "todas" é objeto;
  - "nunca mais as mostrem", "os fazem lembrar" e "os utilizem como facilitadores": são clíticos.
- **Sinais novos:** nenhum. Nenhum deslize real lido da v0.13 à v0.18 deixou de ser sinalizado.
- **Planner:** nos corpora científicos, as frases editadas sem pedido não mudam, salvo uma em `science-2020`. A única razão dessa frase era o falso alarme "a todos trouxe", e o planner deixa de propor essa edição.
- **Suíte e R9:**
  - suíte completa com 1826 testes aprovados e 3 pulados;
  - R9 nos doze corpora idêntico ao da v0.18 em toda linha metamórfica (1629/1632, 557/557, 595/598, 644/644, 566/566, 626/626, 578/578, 633/633, 568/568, 640/640, 565/565, 639/639);
  - três planos passam de `edit` para `no_change`.

## L5 — conferência única (código congelado `78cb2eb` contra o novo `d93c0d8`)

A conferência rodou uma vez, com os dois códigos, depois de L3 e L4 commitados. Nada foi ajustado depois dela.

| Critério | Resultado | Passa |
|---|---|---|
| 1. Erros injetados (semente 18) | idênticos por tipo nos dois corpora | sim |
| 2. Sinais em texto publicado | congelado: 7 deslizes reais e 3 falsos alarmes; novo: os mesmos 7 deslizes e 1 falso alarme | sim |
| 3. Gênero | idêntico (59 `academic` em `science-2019`) | sim |
| 4. Planner em `science-2019` | as mesmas 81 frases nos dois códigos | sim |
| 5. Repetição | nenhum sinal de palavra repetida some | sim |
| 6. R9 com o código novo | 572/572 em `news-sixth` e 648/648 em `science-2019`; idêntico ao congelado; um plano passa de `edit` para `no_change` | sim |

**Sinais em texto publicado, lidos um a um:**
- **deslizes reais, sinalizados pelos dois códigos (7):**
  - "contra contra";
  - "em em";
  - "o o";
  - "de de";
  - "as prisão", numa citação;
  - "os ministros os ministro";
  - "as forma".
- **falsos alarmes que saem (2):** "das big techs" e "Muitos agora se perguntam".
- **falso alarme que fica (1):** "tendo alguns assinalado". É pronome antes de particípio, um padrão novo, registrado sem correção.

**O que a conferência confirma e o que não confirma.** O sexto conjunto tem o composto inglês e o advérbio de tempo, e os dois foram conferidos. Os outros padrões só foram conferidos no desenvolvimento, porque o sexto conjunto não os tem:
- o clítico antes de -em;
- "a todos" como objeto;
- a escrita com barra;
- a série de repetições.

## Limites

- **Ganho no clítico.** A regra do clítico lê como pronome todo "os"/"as" antes de palavra em -em fora de preposição. Um substantivo singular em -em que não está na lista do diagnóstico deixa de ser apontado nessa posição. Isso é erro silencioso, nunca falso erro.
- **Perda aceita em "a todos".** "a todos aluno", sem artigo, deixa de ser apontado.
- **Plural inglês com vogal antes do "s".** O modificador desse composto continua sinalizado ("os home offices").
- **Pronome antes de particípio** ("tendo alguns assinalado"): padrão novo da conferência, não corrigido.
- **Herdados sem mudança:**
  - composto sem hífen ("os conta próprias");
  - P3 com uma pista fraca sozinha (`sci-0048`);
  - clítico + verbo fora da coordenação ("e as reúne");
  - B4 e B9;
  - H1 e H2, que dependem de pessoas.

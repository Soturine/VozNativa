# Auditoria da v0.23

O mantenedor abriu esta rodada em 23/12/2026 ("pode abrir a v0.23 com os padrões novos"). Ela trata dos padrões que a conferência da v0.22 deixou registrados e que passam pelo [critério de entrada](EXECUTION_STATE.md#critério-de-entrada).

O plano foi congelado em `d9aab7e`, e esse commit é o código congelado. O código novo, fixado numa worktree antes da conferência, é `dc501b0`. A evidência bruta fica fora do repositório, em `../v012-integral-evidence/v023-*`, com selo de hashes.

## T1: décimo conjunto de conferência

A regra foi commitada em `4197fbd`, antes de qualquer download. Os manifestos estão em `evals/v023/`.

| Corpus | Fonte e regra | Itens | Sobreposição com conjuntos anteriores |
|---|---|---|---|
| `news-tenth` | Wikinotícias, `Categoria:Brasil`, depois das 1.080 páginas da 0.13 à 0.22 | 120 | 0 páginas |
| `science-2015` | SciELO, janela de 2015 | 120 | 0 pids, 0 DOIs |
| `football` | Wikinotícias, `Categoria:Futebol` | 60 | 0 páginas |
| `species` | cinco revistas de zoologia, veterinária e agricultura, com nome científico repetido nos metadados e no texto | **3 de 20** | 0 pids |

`species` parou no limite fixado, 3.000 registros de metadados. Não afrouxei a regra para completar os 20.

Os dois últimos foram escolhidos porque têm os casos. Eles dizem se uma regra funciona, e não com que frequência o caso ocorre. Nenhum deles é o holdout independente da 1.0.

## Correções (`dc501b0`)

**T3, nome científico.** "(Coturnix coturnix)" era lido como palavra repetida, e a correção automática apagava metade do nome. Agora, num parêntese ou colchete no meio da frase, a maiúscula marca um nome, e não há sinal. No começo da frase, "Gallus gallus é" vira só sugestão. "Mas mas o barco" continua corrigido sozinho. Perda aceita: "Casa casa nova", no começo da frase, deixa de ser corrigido sozinho.

**T4, números colados por "x".** Placar, escala de trabalho e medida ("1x0", "6x1", "10x15 cm") não eram lidos como dado. Trocar o número passava sem aviso, e só escrever "1 x 0" acusava falha. Agora a troca e a inversão dos lados são percebidas, e "1x0", "1 x 0" e "por 1 a 0" valem o mesmo.

**T5, nome divino e clítico.** Em "Deus os abençoe" e "o Senhor as console", "os" e "as" são o pronome. Perda aceita: um erro de plural logo depois de um nome divino ("Deus as pessoa ama") deixa de ser apontado.

## Qualificação no desenvolvimento

Medi o congelado contra o novo nos 23 corpora já lidos.
- **Erros injetados, gênero e planner:** idênticos.
- **Sinais em texto publicado:** somem os quatro falsos alarmes visados. Nenhum sinal novo apareceu.
- **Números colados:** trocas percebidas em 7 de 38 casos no congelado e em 38 de 38 no novo. Em 36 dos 38, só acrescentar espaços não gera alerta. Nos outros 2, a regra que procura troca de papéis pede revisão, sem acusar falha.
- **R9:** 2.935 textos, nenhuma linha perdida e uma ganha (o placar de `n9-0086`).

## T6: conferência única, código congelado (`d9aab7e`) contra o novo (`dc501b0`)

| Critério do plano | Resultado |
|---|---|
| 1 erros injetados | idênticos por tipo nos quatro conjuntos |
| 2 sinais em texto publicado | 15 no congelado (11 deslizes reais, 4 falsos alarmes) e 13 no novo (os mesmos 11 reais, 2 falsos alarmes). Saem "(Rattus rattus)" e "os receba"; nenhum sinal novo |
| 3 gênero e planner | idênticos nos quatro: 56 frases em 23 textos de ciência, 3 frases em 1 texto de `species`, nada em notícias e futebol |
| 4 R9 | nenhuma linha perdida: 571/571 em notícias, 280/280 em futebol, 16/16 em `species` e 649/650 em ciência |
| 5 T3 em `species` | o congelado corta 1 de 3 nomes, "(Rattus rattus)"; o novo não corta nenhum |
| 6 T4 | 13 números colados (7 em futebol, 2 em notícias, 4 em ciência). Trocas percebidas: 4 no congelado, 13 no novo. Só acrescentar espaços acusava falha nos 13 do congelado e em nenhum do novo |
| 7 T5 | o caso apareceu em `football` ("Que Deus os receba"): falso alarme no congelado, nenhum sinal no novo |

Nenhum critério falhou, e **as três regras foram confirmadas em texto nunca lido**. A v0.21 e a v0.22 não tinham conseguido isso. Não fiz nenhuma correção depois da conferência.

A linha do R9 que falha em ciência (`s10-0023`) é uma frase apagada que passa sem aviso. Ela falha igual nos dois códigos.

Os 2 falsos alarmes que restam, "à escolar" e "as fdp", também saem iguais nos dois. O primeiro é grave, porque a correção automática age sobre ele: está na primeira linha da tabela a seguir.

Uma parte continua só com teste sintético: nenhum texto novo trouxe nome científico no começo da frase.

## Padrões registrados, sem correção

| Padrão | Exemplo | Por que não entrou |
|---|---|---|
| **crase certa antes de adjetivo com o substantivo subentendido, com correção automática** | "relacionadas à escolar" (à psicologia escolar) vira "a escolar" | achado da conferência, depois da qual nada muda. Um caso, mas estraga texto certo: cumpre o critério de entrada de uma próxima rodada |
| sigla em minúsculas tomada por singular | "ambas as fdp" (funções densidade de probabilidade) | um caso, na conferência; é sugestão |
| explicação errada para um erro real | em "Ações como estas mantém", o erro é "mantém" no lugar de "mantêm", mas o diagnóstico fala em "estas" com um substantivo | um caso, na conferência; o trecho apontado tem mesmo um erro |
| "fazer" com sujeito no plural antes de tempo | "fizeram um minuto de silêncio" | um caso, herdado da v0.22; é sugestão |
| passiva com "por muitos" | "que por muitos está esquecido" | um caso, herdado da v0.22; é sugestão |
| palavras coladas na fonte | "os teoresd e cinzas" | há um deslize real de digitação ou extração, mas o diagnóstico fala em concordância |

## Herdados e limites

| Item | Estado |
|---|---|
| H1 revisão humana cega, H2 holdout independente | BLOCKED (pessoas): sem eles não há 1.0 |
| B4 condensação; B9 Codex e Gemini | BLOCKED (medição; hosts) |
| composto sem hífen com substantivo; P3 do planner com uma pista fraca sozinha; tratamento misturado com dois destinatários | sem mudança |
| conversa espontânea, comunidades digitais, regionalidade entre 1889 e 1994 | falta fonte licenciada |

- A classificação de cada sinal como deslize ou falso alarme é da equipe. Nenhum revisor humano externo a conferiu.
- As amostras das três regras são pequenas: 3 nomes científicos, 13 números colados e 1 nome divino.
- "0x1F" (hexadecimal) continua sem proteção.

# Auditoria da v0.21

O mantenedor abriu esta rodada em 23/12/2026, a pedido explícito ("pode abrir a v0.21 com os padrões novos"). A conferência da v0.20 tinha deixado um único padrão novo registrado: o clítico antes de verbo em -a ("as qualifica").

O plano foi congelado em `67f47f7`, antes da primeira medida no oitavo conjunto, e esse mesmo commit é o código congelado. Toda a evidência bruta (frases dos corpora, campanhas, registros) fica fora do repositório, em `../v012-integral-evidence/v021-*`, com selo de hashes.

## N1: oitavo conjunto de conferência

A regra foi commitada em `e724427`, antes de qualquer download. Os manifestos estão em `evals/v021/` (`337d057`).

| Corpus | Fonte e regra | Itens | Sobreposição com conjuntos anteriores |
|---|---|---|---|
| `news-eighth` | Wikinotícias, `Categoria:Brasil`, semente 7, depois das 840 páginas da 0.13 à 0.20 | 120 | 0 páginas |
| `science-2017` | SciELO, janela de 2017, semente 11 | 120 | 0 pids, 0 DOIs |

É um holdout novo, mas escolhido pela própria equipe. Não é o holdout independente da 1.0.

## N3: diagnóstico (concordância de plural)

A regra entrou em `344fcbb`. Um "os"/"as" que não vem depois de preposição, diante de palavra com os sufixos verbais derivacionais sem acento -ifica ou -iza, é o pronome. O exemplo é "a superação das dificuldades da amamentação as qualifica como boa mãe".

O sinal é morfológico, e não a terminação em -a sozinha:
- "as técnica" e "as música" continuam sendo erro;
- "as específica" também continua, porque o acento marca o adjetivo.

Antes da correção, varri todos os corpora de desenvolvimento. "os"/"as" antes de -ifica/-iza aparece 4 vezes, todas como clítico, e só uma era sinalizada.

## Qualificação no desenvolvimento

Medi o código congelado contra o novo em dezesseis corpora e no estrato histórico (`v021-dev-frozen`, `v021-dev-new`, `v021-dev-r9`). O código congelado reproduz exatamente a medida final da v0.20.
- **Erros injetados:** idênticos por tipo nos dezessete.
- **Sinais em texto publicado:** só o falso alarme visado some (`s7-0052`, "as qualifica"), junto com a edição do planner que ele causava. Nenhum sinal novo apareceu.
- **R9:** idêntico nos dezessete.
- **Suíte completa:** 1868 testes passaram, 3 foram pulados.

## N4: conferência única, código congelado (`67f47f7`) contra o novo (`344fcbb`)

O código novo ficou fixado numa worktree.

| Critério do plano | Resultado |
|---|---|
| 1 erros injetados | idênticos por tipo nos dois corpora |
| 2 sinais em texto publicado | idênticos nos dois códigos. Li os 8: 5 deslizes reais e 3 falsos alarmes. Os deslizes são "dos município", "pelas situação", "à partir", "às usa lista" e "os seu órgãos". Os falsos alarmes estão abaixo |
| 3 gênero | contagens idênticas |
| 4 planner em `science-2017` | idêntico (79 frases em 28 textos) |
| 5 padrão novo | o oitavo conjunto não tem "os"/"as" antes de -ifica/-iza: N3 fica conferido só no desenvolvimento |
| 6 R9 | idêntico ao congelado: 442/442 e 541/541 linhas marcadas e 120 e 119 limpas, sem linha perdida |

Nenhum critério falhou. Não fiz nenhuma correção depois da conferência.

## Padrões registrados pela conferência, sem correção

Os três falsos alarmes da conferência aparecem igualmente nos dois códigos.

| Padrão | Exemplo | Por que não entrou |
|---|---|---|
| crase antes de adjetivo em -ar | "refere-se à regular participação": o diagnóstico lê "regular" como infinitivo e propõe **correção automática**, que tiraria uma crase certa | separar adjetivo de infinitivo em -ar ("regular", "popular", "similar") pede uma hipótese nova; é o achado mais sério da rodada, porque a ação é automática |
| clítico depois de "e", antes de verbo em -a | "instituindo a violência ... e os coloca na condição", "ensina às crianças lições de poder e as transforma" | é o herdado "e as reúne", agora com dois casos reais; a regra de coordenação da v0.17 exige um clítico antes na mesma frase |

## Herdados e limites

| Item | Estado |
|---|---|
| H1 revisão humana cega, H2 holdout independente | BLOCKED (pessoas): sem eles não há 1.0 |
| B4 condensação; B9 Codex e Gemini | BLOCKED (medição; hosts) |
| composto sem hífen com substantivo ("os conta próprias"); P3 com uma pista fraca sozinha (`sci-0048`) | sem mudança |
| atlas histórico (A3 da v0.20) | NOT_RUN: falta fonte datada com licença |

## O que a conferência e o desenvolvimento não cobrem

- Sem revisão humana: a classificação de cada sinal como deslize ou falso alarme é minha.
- O oitavo conjunto foi escolhido pela própria equipe. Não é o holdout independente da 1.0.
- N3 foi medido só no desenvolvimento, porque o conjunto novo não tem o caso.

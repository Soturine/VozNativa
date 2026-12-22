# Auditoria da v0.18

Rodada dos padrões novos que a conferência da v0.17 deixou registrados. O plano foi congelado em `207e6c7`, antes da primeira medida no quinto conjunto de conferência. O mesmo commit é o código congelado. Toda a evidência bruta (frases dos corpora, rótulos, campanhas) fica fora do repositório, em `../v012-integral-evidence/v018-*`.

## K1 — quinto conjunto de conferência

A regra foi commitada em `f16b6d6`, antes de qualquer texto ser baixado. Os manifestos estão em `evals/v018/`.

| Corpus | Fonte e regra | Itens | Sobreposição com conjuntos anteriores |
|---|---|---|---|
| `news-fifth` | Wikinotícias, `Categoria:Brasil`, semente 7, depois das 480 páginas da 0.13, da 0.15, da 0.16 e da 0.17 | 120 | 0 páginas |
| `science-2020` | SciELO, janela de 2020, semente 11 | 120 | 0 pids, 0 DOIs |

É um holdout novo, mas escolhido pela própria equipe. Não é o holdout independente da 1.0.

## K3 — diagnóstico (concordância de plural)

Duas regras entram, por grafia e por classe fechada:
- **determinante todo em maiúsculas** diante de palavra que não está em maiúsculas: é sigla ("SUAS alterou", Sistema Único de Assistência Social). Um título todo em maiúsculas já não era sinalizado;
- **advérbio depois de determinante**:
  - em -mente com radical de quatro letras ou mais ("dos aproximadamente", "das estritamente"). A mesma regra passa a valer depois de "os"/"as", onde antes qualquer -mente era pulado, e recupera um acerto: "as semente" volta a ser sinalizado;
  - os advérbios de lugar entram na classe fechada que o diagnóstico já tinha ("todos acima", "essas além").

**Uma regra saiu no desenvolvimento.** O termo composto sem hífen ("os conta próprias") foi lido por gênero: palavra singular seguida de palavra plural do outro gênero. A medida de desenvolvimento mostrou que a grafia não dá o gênero: "os próximo dias", "os autore modernistas" e "os problema econômicas" são erros injetados que a regra escondia (concordância injetada 37 → 36 em `science` e 32 → 30 em `news-fresh`). Pelo critério do plano a regra foi revertida (`c55482e`) e os três casos viraram testes de controle. "os conta próprias" continua sendo um falso alarme, agora registrado como limite.

**Desenvolvimento** (dez corpora já lidos, código congelado contra o novo, `v018-dev-new2`):
- nenhum tipo de erro injetado caiu em nenhum corpus;
- somem seis dos sete falsos alarmes visados ("SUAS" quatro vezes, "dos aproximadamente", "todos acima") e três do mesmo padrão em corpora antigos ("das estritamente", "dos relativamente", "essas além");
- nenhum sinal novo apareceu; nenhum deslize real lido da v0.13 à v0.17 deixou de ser sinalizado.

## K4 — planner (tríade)

Nos rótulos das conferências da v0.15, da v0.16 e da v0.17, a tríade foi proposta 40 vezes em texto científico, e só 2 eram `justified`. A detecção contava dois itens de sufixo abstrato (-ção, -dade, -mento), e quase toda tríade assim era lista real de termos técnicos. A mudança:
- um item conta como vago quando tem um adjetivo avaliativo (a lista que o catálogo já tinha) ou um substantivo de qualidade da mesma família, numa lista nova do catálogo (`evaluative_nouns`: "eficiência", "agilidade", "inovação", "transparência"...);
- o sufixo abstrato deixa de contar sozinho. A tríade continua precisando de dois itens vagos.

**Planner nas discussões científicas**, frases editadas sem pedido:

| Corpus (rótulos) | Congelado | Novo | Frases que saíram | `unjustified` + `meaning_risk` |
|---|---|---|---|---|
| science 2024 (rótulos da v0.15) | 101 | 90 | 11: 5 `unjustified`, 2 `meaning_risk`, 3 `debatable`, 1 `justified` | 22/101 (21,8%) → 15/90 (16,7%) |
| science 2022 (rótulos da v0.16) | 87 | 70 | 17: 5 `unjustified`, 5 `meaning_risk`, 7 `debatable` | 20/87 (23,0%) → 10/70 (14,3%) |
| science 2021 (rótulos da v0.17) | 99 | 79 | 20: 13 `unjustified`, 7 `debatable` | 23/99 (23,2%) → 10/79 (12,7%) |
| science 2023 (sem rótulos) | 85 | 60 | 25, lidas uma a uma: as 14 tríades eram listas reais; as outras 11 (conectivos, cadeias, um gerúndio) saíram porque perderam companhia, e nenhuma pedia edição | — |

Nenhuma frase entrou. **Uma frase `justified` saiu** (`sci-0048`, "É válido ressaltar que..."): o que a justificava era o metadiscurso vazio. Sem a tríade, que ali era uma lista real ("sua abrangência e relevância"), sobra uma pista fraca sozinha, e a regra P3 não age sobre uma pista fraca isolada. É a perda registrada da mudança no desenvolvimento.

**Fora da ciência**, 43 tríades deixam de ser apontadas em `fire-trial`, `news`, `news-fresh`, `news-third` e `news-fourth`; ficam 2 ("competência, seriedade e com foco"; "seguro, ágil e inteligente"). Li as 43:
- 41 são listas reais: incisos de lei (ECA, LGPD), nomes de órgão e de área ("ciência, tecnologia e inovação"), listas técnicas, ou casamentos da expressão que atravessam orações ("dos titulares, prestar esclarecimentos e adotar providências");
- 2 têm tom de slogan ("mais transparência, participação e respeito", "com transparência, paciência e garantismo"), mas estão dentro de citação direta, que um revisor não editaria.

Em texto científico a tríade passa de 128 apontamentos para nenhum nos quatro corpora.

Perda aceita: tríade de abstratos sem palavra avaliativa ("foco, propósito e alinhamento") deixa de ser apontada.

## Qualificação no desenvolvimento

- Suíte completa: 1812 passaram e 3 foram pulados (com `PYTHONUTF8=1`).
- Campanha offline (R9) idêntica à da v0.17 nos dez corpora: 1629/1632, 557/557, 595/598, 644/644, 566/566, 626/626, 578/578, 633/633, 568/568 e 640/640. Só mudam decisões do planner (`edit` → `no_change`: 4, 0, 0, 3, 0, 7, 2, 3, 1 e 4).
- Instalação da wheel num venv novo: versão `0.18.0rc1`; as mudanças funcionam ("SUAS mudará", "dos praticamente" e "todos ali" deixam de ser sinalizados; "as semente" e "As bicicleta" continuam; "prevenção, mitigação e preparação" deixa de ser tríade e "eficiência, agilidade e inovação" continua); `doctor` OK.

## K5 — conferência única (código congelado `207e6c7` contra o novo `7e404c6`)

| Critério | Congelado | Novo | Resultado |
|---|---|---|---|
| 1. Erros injetados: nenhum tipo cai | notícias e ciência | idênticos, tipo por tipo | passa |
| 2. Sinais em texto publicado: nenhum deslize real perdido, falsos alarmes não aumentam | 6 reais, 10 falsos | 6 reais, 9 falsos | passa; sai "esses acima" |
| 3. Gênero (sem mudança esperada) | science-2020: 55 `academic`; news-fifth: 0 | 55; 0 | passa |
| 4. Planner em science-2020: fração `unjustified` + `meaning_risk` menor; nenhuma `justified` perdida | 25/87 (28,7%) | 17/76 (22,4%) | passa; `justified` 3 e 3; as 11 que saíram: 7 `unjustified`, 1 `meaning_risk`, 3 `debatable` |
| 5. Tríades que o novo deixa de apontar em news-fifth: nenhuma é fórmula real | 5 | 0 | passa; são listas reais, nomes de órgão e uma citação |
| 6. R9 nos dois corpora novos, sem linha perdida | — | news-fifth 565/565; science-2020 639/639 | passa |

**Sinais em texto publicado**, lidos um a um:
- reais (iguais nos dois códigos): "leu leu", "as exigência", "dos estudo", "as frequência", "das prevalência", "das amostra";
- falsos alarmes:
  - "esses acima" ("valores esses acima dos 10%"), que o novo deixa de sinalizar;
  - padrões novos, iguais nos dois códigos:
    - "teste teste", quatro vezes, numa citação literal de uma mensagem de teste;
    - "as utilizem": clítico depois de vírgula, antes do subjuntivo;
    - "as big techs": termo inglês sem k, w ou y nas duas palavras;
    - "Esses agora": advérbio de tempo depois de pronome;
    - "a todos trouxe": pronome objeto antes do verbo;
    - "os sob": escrita inclusiva ("as/os professores/as estagiárias/os sob").

Pela regra congelada, os padrões novos ficam registrados sem correção.

**Planner.** Das 11 frases que saíram, 7 tinham a tríade, seis delas como único motivo (todas listas reais: "densidade, absorção e porosidade", "largura, profundidade e velocidade"); uma era o falso alarme "esses acima"; e três (dois conectivos e uma cadeia) saíram porque o texto inteiro passou a `no_change` (s5-0053 e s5-0060). As três frases `justified` do congelado continuam propostas. A leitura das 87 frases foi feita por modelo, não por pessoa: é descritiva e não sustenta afirmação de qualidade. Rótulos em `../v012-integral-evidence/v018-conf-f3/f3-science-2020.jsonl`.

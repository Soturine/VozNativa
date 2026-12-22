# Auditoria da v0.17

Rodada dos padrões que a conferência da v0.16 deixou registrados. O plano foi congelado em `96c14d7`, antes da primeira medida no quarto conjunto de conferência. O mesmo commit é o código congelado. Toda a evidência bruta (frases dos corpora, rótulos, campanhas) fica fora do repositório, em `../v012-integral-evidence/v017-*`.

## K1 — quarto conjunto de conferência

A regra foi commitada em `1ce2513`, antes de qualquer texto ser baixado. Os manifestos estão em `evals/v017/`.

| Corpus | Fonte e regra | Itens | Sobreposição com conjuntos anteriores |
|---|---|---|---|
| `news-fourth` | Wikinotícias, `Categoria:Brasil`, semente 7, depois das 360 páginas da 0.13, da 0.15 e da 0.16 | 120 | 0 páginas |
| `science-2021` | SciELO, janela de 2021, semente 11 | 120 | 0 pids, 0 DOIs |

É um holdout novo, mas escolhido pela própria equipe. Não é o holdout independente da 1.0.

## K3 — diagnóstico (concordância de plural)

O que vem depois de um determinante plural continua sendo lido por classe de palavra, grafia e posição, nunca por lista de palavras:
- **maiúscula dentro da palavra**: sigla ou marca ("as eSF", "os iPhone");
- **modificador de termo estrangeiro composto**: a palavra seguinte tem grafia estrangeira ("dos serial killers", "os smart watches");
- **imperfeito com hiato acentuado** (-ía, -íam): é verbo, como o -ia ("um homem armado os instruía");
- **pronome coordenado**: depois de "e", "ou" ou "nem", um "os"/"as" cujo par três ou quatro palavras antes já foi lido como pronome, antes de verbo em -a ou -e ("que os oprime e os explora"). Um verbo no plural logo depois, sem pontuação no meio, faz da sequência um sujeito ("os chamou e as menina vieram"), que continua sinalizado.

**Acerto perdido aceito:** "baía" tem a mesma terminação do imperfeito, e "as baía" deixa de ser sinalizado.

**Desenvolvimento** (oito corpora já lidos, código congelado contra o novo):
- nenhum tipo de erro injetado caiu em nenhum corpus;
- os sete falsos alarmes da conferência da v0.16 sumiram: "dos serial", "os instruía", "os explora", "as eSF" (duas vezes) e "das eSF";
- nenhum sinal novo apareceu; os quatro deslizes reais da conferência da v0.16 continuam sinalizados.

A primeira versão da regra de coordenação olhava a palavra depois do verbo mesmo depois de vírgula ("que os oprime e os explora, incorporam") e não tirava o caso real. Foi corrigida no desenvolvimento, com um teste, e a medida de desenvolvimento foi refeita no código commitado (`v017-dev-new2`).

## K4 — planner (cadeia nominal)

Duas mudanças na pista `nominal_chain`, nenhuma por gênero:
- "N de N" sem artigo é substantivo composto ("instrumento de avaliação", "aquisição de conhecimento"). Só "N do/da/dos/das N" conta como cadeia;
- uma cadeia que se repete no mesmo texto é termo daquele texto ("hibridização do pensamento", quatro vezes no mesmo artigo).

Abster-se em texto `unknown` longo foi descartado no plano: o mesmo `unknown` cobre ofícios e textos corporativos, que são o alvo da pista.

**Planner nas discussões científicas**, frases editadas sem pedido:

| Corpus (rótulos) | Congelado | Novo | Frases que saíram | `unjustified` + `meaning_risk` |
|---|---|---|---|---|
| science 2024 (rótulos da v0.15) | 115 | 101 | 14: 12 `unjustified`, 2 `meaning_risk`, 0 `justified` | 36/115 (31,3%) → 22/101 (21,8%) |
| science 2022 (rótulos da v0.16) | 104 | 87 | 17: 15 `unjustified`, 2 `debatable`, 0 `justified` | 35/104 (33,7%) → 20/87 (23,0%) |
| science 2023 (sem rótulos) | 104 | 85 | 19, lidas uma a uma: nenhuma pedia edição | — |

Nenhuma frase entrou. Parte das que saíram não tem cadeia nominal: com menos pistas fracas, o texto inteiro passa a `no_change` (19 decisões em oito corpora, todas `edit` → `no_change`).

**Fora da ciência**, 41 cadeias deixam de ser apontadas em `fire-trial`, `news`, `news-fresh` e `news-third` (`literary` não tinha nenhuma). Li uma a uma:
- 39 são substantivos compostos, nomes de órgão ou de ação ("Arguição de Descumprimento"), termos legais ("cumprimento de obrigação") ou termos repetidos;
- 2 são discutíveis, e um revisor talvez pedisse um verbo: "não determinou a realização de investigação" e "passíveis de recebimento de pagamento".

## Qualificação no desenvolvimento

- Suíte completa: 1802 passaram e 3 foram pulados (com `PYTHONUTF8=1`, como na v0.16).
- Campanha offline (R9) idêntica à da v0.16 nos oito corpora: 1629/1632, 557/557, 595/598, 644/644, 566/566, 626/626, 578/578 e 633/633. Só mudam decisões do planner (`edit` → `no_change`: 3, 2, 0, 2, 3, 3, 0 e 3).
- Instalação da wheel num venv novo: versão `0.17.0rc1`; as mudanças funcionam ("as eMulti", "as acompanha" coordenado, "os instruía" e "os smart watches" deixam de ser sinalizados; "As bicicleta" continua; "equipamento de medição" deixa de ser cadeia e "implementação da validação" continua); `doctor` OK.

## K5 — conferência única (código congelado `96c14d7` contra o novo `c22c96e`)

| Critério | Congelado | Novo | Resultado |
|---|---|---|---|
| 1. Erros injetados: nenhum tipo cai | notícias e ciência | idênticos, tipo por tipo | passa |
| 2. Sinais em texto publicado: nenhum deslize real perdido, falsos alarmes não aumentam | 6 reais, 8 falsos | os mesmos 14 sinais | passa |
| 3. Gênero (sem mudança esperada) | science-2021: 51 `academic`; news-fourth: 2 | 51; 2 | passa |
| 4. Planner em science-2021: fração `unjustified` + `meaning_risk` menor; nenhuma `justified` perdida | 42/122 (34,4%) | 23/99 (23,2%) | passa; `justified` 3 e 3; as 23 que saíram: 19 `unjustified`, 4 `debatable` |
| 5. Cadeias que o novo deixa de apontar em news-fourth: nenhuma é problema real | 16 | 9 | passa; as 7 que saíram são nomes de órgão ou de sistema, compostos e um termo repetido |
| 6. R9 nos dois corpora novos, sem linha perdida | — | news-fourth 568/568; science-2021 640/640 | passa |

**O K3 não teve efeito na conferência.** Nenhum dos quatro padrões corrigidos aparece no quarto conjunto: os sinais em texto publicado são idênticos nos dois códigos. A correção fica conferida só no desenvolvimento, sem regressão no conjunto novo.

**Sinais em texto publicado**, lidos um a um (iguais nos dois códigos):
- reais:
  - "das página", "o o servidor", "seus propósito", "dos discente";
  - "esses cara" e "as coisa", ambos em fala transcrita (o diagnóstico os marca como sugestão, não como erro);
- falsos alarmes, todos padrões novos:
  - "SUAS alterou", "SUAS delineou", "SUAS delegou", "SUAS mudará": a sigla em maiúsculas (Sistema Único de Assistência Social) lida como o possessivo "suas";
  - "dos aproximadamente" e "todos acima": advérbio depois de determinante;
  - "e as reúne": clítico + verbo sem par coordenado, o limite já registrado;
  - "os conta próprias": termo composto escrito sem hífen.

Pela regra congelada, os padrões novos ficam registrados sem correção.

**Planner.** Das 23 frases que saíram, 19 tinham cadeia nominal; as outras quatro saíram porque o texto inteiro passou a `no_change` (s4-0010, onde "produção de inovação" se repete sete vezes). As três frases `justified` do congelado continuam propostas. O motivo que mais erra agora é a tríade sobre lista real ("prevenção, mitigação e preparação", "cicatrização, neovascularização e infiltração linfocitária"). A leitura das 122 frases foi feita por modelo, não por pessoa: é descritiva e não sustenta afirmação de qualidade. Rótulos em `../v012-integral-evidence/v017-conf-f3/f3-science-2021.jsonl`.

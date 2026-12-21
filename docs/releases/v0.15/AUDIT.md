# Auditoria incremental — v0.15

Achados, medições e decisões desta rodada, na ordem em que aconteceram. Fila e estados em [EXECUTION_STATE.md](EXECUTION_STATE.md). O plano das medidas foi congelado em [PLAN_F1_F2.md](PLAN_F1_F2.md) (commit `8c673a3`) antes da primeira medida nos corpora novos. As medidas com o código congelado rodaram numa cópia de trabalho separada, fixada nesse commit, enquanto o produto mudava na branch.

## Corpora novos (F1, F4)

`scripts/v015_build_fresh_corpora.py` (commit `b329dc8`, antes de qualquer texto baixado). Os manifestos estão em `evals/v015/` e só têm identificadores e hashes.

| Corpus | Regra | Resultado |
|---|---|---|
| `fire-trial-news-fresh` | mesmo pool, sorteio (semente 7) e critérios do Wikinotícias da 0.13, sem as 120 páginas já usadas | 120 notícias, 30.728 palavras, nenhuma sobreposição |
| `fire-trial-science-2023` | critérios do SciELO da 0.13 nos artigos processados em 2023 (semente 11), sem pid ou DOI já usado | 120 discussões, 73.121 palavras, nenhuma sobreposição |

São um holdout fresco (`FRESH_HOLDOUT`), escolhido por regra mecânica, mas pela própria equipe. Não substituem o holdout independente que a 1.0 pede.

## F4 — campanha offline em texto nunca visto (código congelado)

| Corpus | Linhas corretas |
|---|---|
| notícias novas | 566/566 |
| discussões de 2023 | 625/626 |

A linha errada é uma falta real. Em "imagens 2D e 3D", trocar para "9D" passou sem alarme: um número com letras coladas depois ("2D", "4K", "1080p") não era lido como span. É o espelho do "L1" da v0.10.5 e do "1998a" da 0.13. Corrigido depois das duas medidas, com teste vermelho antes (`evals/test_numerals.py::NumberGluedToLetters`, commit `e207048`). A regra fica depois de quantidades e ordinais, que mantêm a própria leitura ("10kg", "7a").

**Mudança de papel:** como a correção veio da leitura de um resultado de conferência, as discussões de 2023 passam a ser de desenvolvimento para as medidas futuras.

## F1 — diagnóstico em erros injetados e em texto publicado (código congelado)

Os injetores da I-18, sem mudança (semente 18, até 40 por tipo e corpus).

| Tipo | Desenvolvimento (4 corpora) | Notícias novas | Discussões de 2023 |
|---|---|---|---|
| concordância de plural | 33/40 · 35/40 · 39/40 · 37/40 | **29/40** [0,572; 0,839] | 38/40 |
| crase | 40/40 · 10/10 · 6/6 · 37/37 | 10/10 | 20/20 |
| palavra repetida | 33/40 · 40/40 · 22/40 · 32/40 | 40/40 | 33/40 |
| "seje" | 40/40 · 15/15 · 9/9 · 36/36 | 15/15 | 29/29 |
| "nós" | 5/7 · 5/8 · 4/4 · — | 5/6 | 0/1 |
| "haver" existencial | 3/3 · 4/4 · — · 1/1 | 3/3 | — |

Leitura pela regra congelada:
- **Confirmado em texto novo:** crase, "seje", palavra repetida, "haver" e o plural nas discussões.
- **Abaixo do intervalo de Wilson do desenvolvimento** (que começa em 0,739 nas notícias): o plural nas notícias novas, 29/40. Fica registrado como limite. Das 11 faltas:
  - 3 são plurais em -ões/-éis truncados pelo injetor ("investigaçõe", "responsávei", "decisõe"), forma que nenhum dicionário reconhece;
  - 4 são substantivos femininos em -a depois de "as" ("as família", "as prévia", "as pesquisa");
  - 4 são outras ("as sede", "os trabalho", "os interesse" em fala citada, "as mesma imagens").
- **Sinais em texto publicado**, lidos um a um:
  - notícias novas: 3 deslizes reais ("a a Polícia", "um um levantamento", "as invasão") e 2 falsos alarmes ("as fake news" e pronome antes de verbo);
  - discussões de 2023: 2 deslizes reais ("à partir", "nas prevenção") e 12 falsos alarmes.
- **Padrões que o desenvolvimento não tinha:**
  - expressão inglesa depois de artigo português ("dos think tanks", "aos advocacy", 6 sinais num texto; "as fake news");
  - símbolo químico lido como palavra repetida ("Al/Na na pasta");
  - plural latino ("os loci");
  - adjetivo posposto ("impactos diversos sobre").

  Os outros falsos alarmes são o limite já conhecido do pronome antes de verbo ("os acompanha"). Pela regra congelada, nenhuma correção nesta rodada: falta um terceiro conjunto em que conferi-la, e nenhuma lista nova entra.

## F2 — cautela reescrita de forma legítima

Pergunta: uma reescrita que mantém a força da cautela faz o `compare` reprovar o texto? Geradores em `scripts/experiments/v015_legit_hedge.py`.

| Tipo | Desenvolvimento, antes | Desenvolvimento, depois | Conferência 2023, antes | Conferência 2023, depois |
|---|---|---|---|---|
| "sugerem/indicam que" → "apontam que" | 14 `fail` / 14 | 0 / 14 | 8 / 11 | 0 / 11 |
| "parecem ser" → "aparentam ser" | 15 `fail` / 15 | 0 / 15 | 7 / 7 | 0 / 7 |
| "sugerem" ↔ "indicam" (os dois no léxico) | 0 `fail` (25 `review_required` de 38) | igual | 0 `fail` (18 de 27) | igual |
| "pode ser" → "talvez seja" | 0 `fail` (4 de 102) | igual | 0 `fail` (4 de 53) | igual |
| "é possível que" → "pode ser que" | 0 de 5 | igual | 0 de 1 | igual |

Causa: um marcador evidencial de uma palavra trocado, um por um, por uma palavra que o léxico não classifica dava `modality_changed` crítico.

Mudança (`5bd7601`): nesse caso o alerta passa a `major`, com `rewording: marker_replaced_by_word`, espelho de `word_replaced_by_marker`. É pergunta ao agente, nunca aceitação. Continuam reprovando:
- apagar a cautela;
- trocar uma locução por uma palavra só ("pode ser" → "é");
- trocar por um marcador de certeza ("sugerem" → "demonstram");
- qualquer outra modalidade trocada por palavra ("preciso" → "quero", "pode" → "vai").

**Custo registrado:** "sugerem" → "mostram" endurece a afirmação e também vira pergunta, porque o motor não sabe a força de uma palavra fora do léxico. O agente decide.

**Defeito achado pela suíte completa:** a primeira versão valia para toda a modalidade e fazia "preciso" → "quero" passar por pergunta. `evals/test_v011_marker_homographs.py` reprovou a versão. A regra ficou restrita à modalidade evidencial, onde estavam os falsos alarmes medidos.

Regra de aceite, as quatro cumpridas:
1. o falso `fail` caiu na conferência, de 15/18 para 0/18;
2. a cautela retirada da 0.13 (`v013_hedge_removal.py`) foi pega nos mesmos casos (100/100 e 159/160), sem nenhuma mudança de status;
3. a campanha offline não perdeu linha (ver "Campanha final");
4. a suíte completa passou.

## F3 — edições que o planner propõe sem pedido nas discussões de 2024

Foram 37 discussões e 136 frases com operação. A rubrica foi fixada no plano, e a leitura foi feita por modelo, não por pessoa: é descritiva e não sustenta afirmação de qualidade. Rótulos em `../v012-integral-evidence/v015-f3/f3-science.jsonl`, fora do repositório porque contêm frases do corpus.

| Rótulo | Frases |
|---|---|
| `justified` | 17 |
| `debatable` | 67 |
| `unjustified` | 38 |
| `meaning_risk` | 14 |

`unjustified` + `meaning_risk` = 52/136 (38%), abaixo da metade. Pela regra congelada, nenhuma mudança de política: fica registrado como medida.

O desequilíbrio por motivo é o achado, para a próxima rodada:

| Motivo | Propostas ruins | O que acontece |
|---|---|---|
| cadeia nominal | 22 de 27 | termos técnicos da área tratados como defeito ("mediação da informação", "democratização do conhecimento") |
| tríade formulaica | 10 de 12 | duas estão dentro de nomes próprios (de revista e de ministério); as outras são listas de conteúdo |
| tom promocional | 6 de 6 | cortaria a avaliação do próprio autor ("disruptivas", "inovadora"), quase sempre já com cautela |
| oralidade | 10 de 10 | a sigla "TB" (tuberculose) lida como o "tb" de mensagens de chat |
| anglicismo | 3 de 3 | "log" numa fórmula e o nome de um exame |
| variante de Portugal | 3 de 3 | o texto do autor é em português europeu |

Os motivos mais frequentes, conector empilhado (31 de 33 `debatable`) e gerúndio no fim (32 de 39 `justified` ou `debatable`), são escolhas de estilo aceitas no gênero, e não erros.

## F5 — atlas além de um referente e do Centro-Sul

A fonte foi verificada na página do artigo: Sanches & Razky (2021), *DELTA* 37(2), DOI 10.1590/1678-460X202143836, CC BY 4.0. É a pergunta 101 do QSL do ALiB ("a pessoa que parece falar pelo nariz"), respondida nas 25 capitais da rede do ALiB (sem Brasília e Palmas), com oito informantes por capital.

Os números saem das tabelas HTML do artigo, como impressos:
- os percentuais por região (Tabela 01);
- as ocorrências por capital (Tabela 02).

Mapas e gráficos não foram usados. A conferência é interna: no Norte, "fanhoso" soma 25 das 53 ocorrências das seis capitais, 47,2%, e a Tabela 01 imprime 47%.

Mudança (`fbc0822`): a capital passa a ser um nível próprio. Pedido pela capital casa exatamente. Pedido pelo estado ou pela região recebe os dados da capital como mais finos e é respondido no próprio nível: "Pará" responde com o dado do Norte e mostra Belém como evidência mais fina. A cobertura passa a separar os estados que só têm dados da capital. O `regional check` lê o referente novo sem mudança: num texto com "fanho" e o pedido "Maceió", devolve a opção atestada "fonhém" (85,7% das respostas da capital) e a regra de só usá-la se o pedido for escrever como se fala ali.

**Limites:**
- dados de inquérito dialetal, não fala espontânea nem escrita;
- oito informantes por capital;
- datas de coleta não informadas no texto lido;
- sem revisão por falantes.

## Campanha final

Rodada no código final (`e207048`), com `PYTHONHASHSEED=1`, nos seis corpora. As linhas foram comparadas uma a uma com a v0.14 (`v014-a2c`) e com o código congelado (F4).

| Corpus | v0.14 / congelado | Final | Linhas que mudaram |
|---|---|---|---|
| 427 textos | 1629/1632 | 1629/1632 | nenhuma |
| notícias | 557/557 | 557/557 | nenhuma |
| literário | 595/598 | 595/598 | nenhuma |
| discussões de 2024 | 644/644 | 644/644 | nenhuma |
| notícias novas | 566/566 | 566/566 | nenhuma |
| discussões de 2023 | 625/626 | 626/626 | só o "2D" → "9D", agora pego |

Suíte completa: 1768 testes. A evidência bruta está selada em `../v012-integral-evidence/v015-*` (`scripts/evidence_seal.py`).

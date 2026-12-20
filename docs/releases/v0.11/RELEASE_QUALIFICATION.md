# Qualificação da v0.11.0

> Critérios Q01–Q13 congelados no CP0 ([`PLAN.md`](PLAN.md#critérios-de-qualificação-q01q13-congelados)); nenhum foi afrouxado. Escopo congelado pelo mantenedor em 08/12/2026 (fechamento enxuto): só correções bloqueantes; o resto é backlog classificado abaixo. Os critérios R1–R18 da v0.10.5 ficam em [`../v0.10.5/RELEASE_QUALIFICATION.md`](../v0.10.5/RELEASE_QUALIFICATION.md), sem edição.

## Decisão

**`0.11.0rc1`, release candidate, não estável.** A regra congelada exige Q01, Q02, Q04, Q05, Q08, Q09, Q12 e Q13 PASS, Q03 medido com protocolo válido e CI final 8/8. Q03 não foi executado, Q04 e Q05 estão parciais e Q01 tem estados por requisito desatualizados: a versão sai como candidata, com as limitações abaixo. O mantenedor autorizou merge na `main`, tag e GitHub Release em 08/12/2026; PyPI não foi autorizado e não é publicado. O merge leva junto a 0.10.5, que nunca teve tag própria (o PR #4 passa a constar como integrado).

## Critérios

| # | Estado | Evidência |
|---|---|---|
| Q01 | PARTIAL | holdouts e tarefas históricas intactos (`git diff 52395e1 -- evals/v0105/prospective_tasks.json evals/v0105/live_tasks.json` vazio); todo requisito de [`TRACEABILITY.md`](TRACEABILITY.md) tem estado, mas os estados por linha foram fixados no início da rodada e não foram atualizados item a item; o estado final está na matriz abaixo |
| Q02 | PASS | `qualify --scope release --offline` em `c9b729c`: validator, unittest, semantic dev, holdouts (segurança e estrito), regressão de decisão e de roteador, códigos de saída e pacote PASS; suíte completa OK nas duas codificações. Uma mudança desta rodada (acréscimo de modalidade como pergunta) fazia falhar o caso congelado `mod-006` e foi revertida para manter o piso |
| Q03 | NOT_RUN | a campanha B0/B3/B4/B5 com 3 repetições não foi executada. Houve três campanhas prospectivas internas com 2 repetições e juiz cego ([AUDIT](AUDIT.md)); elas não seguem o protocolo do Q03 e não são declaradas como ganho. Nenhuma afirmação de ganho editorial |
| Q04 | PARTIAL | `evals/v011/diagnose_cases.json` 22/22 (base 20/22); falsos alarmes do diagnóstico em corpus real não medidos |
| Q05 | PARTIAL | contrato do corpus privado testado com fixtures sintéticas; `privacy_gate` PASS em cada commit da rodada; árvore atual saneada. A exposição residual no histórico já publicado ([`PRIVACY_EXPOSURE.md`](PRIVACY_EXPOSURE.md)) espera decisão do mantenedor |
| Q06 | PARTIAL | sessões reais da Skill no Claude Code medidas nas campanhas (ativação e fluxo separados); Codex como host da Skill não medido nesta rodada |
| Q07 | NOT_RUN | piloto de voz e contextos T12–T15 adiados para a v0.12 (CP4) |
| Q08 | PASS | documentos longos: testes de retomada, falha injetada e unidade protegida (`test_v08_integrity`, `test_document_rewrite`), DOCX (`test_v09_docx`); render no Word `NOT_RUN` explícito, como o critério admite |
| Q09 | PASS | `evals/test_v011_detector_isolation.py`: nenhum módulo do produto refere os detectores; `compare` e `rewrite` num interpretador novo não os carregam; `detector_bench` sem execução live (LIVE_NOT_RUN) |
| Q10 | PARTIAL | juiz de outro fornecedor (Codex, `gpt-6.2-sol`) executado pelo harness e observado; revisão humana cega `NOT_RUN` |
| Q11 | PARTIAL | Assertiva (estático) e Derivanta Engine/Framework rodados sobre o VozNativa durante a rodada; não reexecutados sobre a revisão final; o VozNativa não foi usado sobre os documentos deles (CP11 adiado) |
| Q12 | PASS | suíte verde nas duas codificações; sdist → wheel → venv → smoke PASS (`qualify`); bateria de mutantes dos guards novos 12 de 12 mortos (A-27); `compare` em 17.600 palavras 1,02× a v0.10.5 em CPU (1,03× em tempo de parede; em 8.800 palavras 1,17×, fora do critério) |
| Q13 | PASS | esta decisão, por SHA, com migração ([`MIGRATION.md`](MIGRATION.md)) e limitações explícitas |

CI remoto: `workflow_dispatch` no fechamento. A primeira execução (run 48116220925, em `819ac58`) falhou nos jobs Ubuntu, na revisão humana por pseudo-terminal: uma revisão assinada lida por `compare --judgment` saía `human_review_claimed`, porque o campo `relation_evidence`, escrito pelo motor desde a v0.10.5, entrava no corpo assinado. Bloqueador de integridade do contrato de revisão humana, corrigido em `b30fa06` (campos do motor fora do corpo canônico; adulterar o conteúdo continua invalidando a assinatura; teste de regressão). Segunda execução (run 48119517278, em `b30fa06`): **8/8 success** (testes 3.11/3.12/3.13 em Ubuntu e Windows, mais o pacote nos dois). `qualify --scope release --offline` em `b30fa06`: todos os gates locais PASS; INCOMPLETE só pelos itens NOT_RUN (holdout independente, revisão humana cega) e pelo pty, que só roda no CI.

## Matriz final de requisitos

| Estado | Itens |
|---|---|
| **Concluídos** | contrato do corpus privado (CP2); `--provider-env minimal` (CP13); plano com modo e quatro níveis de autoridade (CP5); juiz cego de outro fornecedor com âncoras (CP9); registro por tentativa (CP6); leitura do pedido explícito; contrato de condensação no juiz (enxuto); correções do gate V011-GAP-03, 06, 11, 16, 19, 22, 24, 27, 35, 37; dados V011-GAP-31, 33; diagnóstico V011-GAP-01, 12, 13; privacidade V011-GAP-10, 28 (ponta); leitura semântica de 113 testes herdados, 58 arquivos de dados, benchmarks, `numerals`, `spans`, `features`; três campanhas prospectivas internas; metodologia permanente |
| **Parciais** | rastreabilidade por linha (Q01); falsos alarmes do diagnóstico (Q04); privacidade do histórico (Q05); hosts (Q06); independência (Q10); dogfood (Q11); auditoria do código de produto (módulos sem teste direto `corpus/prepare`, `corpus/verify`, `__main__`; prompts lidos só em parte) |
| **Bloqueados por recurso externo ou decisão** | revisão humana cega e holdout independente (pessoas reais); remediação do histórico (mantenedor); render DOCX no Word (máquina com Word) |
| **Pendentes (adiados para a v0.12)** | Q03 campanha de ganho; CP4 Voice Profile v3 e Q07; CP10 hosts; CP11 dogfoods recíprocos; CP12 Observatory com dados da v0.11; V011-GAP-14, 34, 36 |

## Pendências classificadas

| Classe | Itens | Recomendação |
|---|---|---|
| Bloqueantes da release estável | Q03 não executado; Q04 falsos alarmes não medidos; Q05 exposição histórica; Q01 estados por linha | v0.11.0 estável só depois deles, ou v0.12 |
| Melhorias não bloqueantes | V011-GAP-36 (correção de grafia de palavra modal recusada; opção c medida, exige suíte congelada nova); V011-GAP-34 (redator e juiz com contratos diferentes num resumo; bloco testado e rejeitado); engine com juiz é o braço que menos entrega (Skill é o caminho recomendado) | v0.12 |
| Dívidas técnicas | taxonomia de reformulação de negação (V011-GAP-11; 7 críticos restantes por rotular); listas de homógrafos (V011-GAP-31, sem efeito real medido); `features` perde a caixa ("RS"); `numerals` não lê "uma hora e meia" nem "às duas e meia"; `nos_agreement` com lista fechada (V011-GAP-14); `compare` 1,17× em 8.800 palavras | v0.12, pela ordem; nenhuma lista ampliada caso a caso ([METHODOLOGY](../../evaluation/METHODOLOGY.md)) |
| Pesquisas futuras | substituir sinais de contagem de marcadores por leitura do juiz onde a precisão medida é baixa; avaliações de flexibilidade (respostas válidas múltiplas, não editar texto adequado); ablações agente puro × Skill × engine com custo | v0.12+ |
| Funcionalidades das próximas versões | Voice Profile v3 (CP4); hosts (CP10); Observatory da v0.11 (CP12); DOCX renderizado | v0.12 |
| Dependências humanas ou externas | revisão humana cega; holdout independente escrito por outra pessoa; decisão sobre o histórico publicado; Word para o render; autorização de PyPI | mantenedor |

## Limitações explícitas

- Nenhuma afirmação de ganho editorial ou de superioridade sobre a v0.10.5: no conjunto prospectivo 3 a Skill v0.11 ficou dentro do ruído e levemente abaixo.
- Juiz de modelo é modelo; nenhum resultado desta rodada foi revisado por pessoas.
- Os conjuntos prospectivos são internos (mesmo autor das tarefas e do código).
- Correção de grafia de palavra modal pode ser recusada (bloqueio conservador, nunca aceitação silenciosa).

## Errata (VN12-CP0, 14/12/2026)

Acrescentada na v0.12 sem alterar o texto acima nem os resultados; reconciliação em [`../v0.12/PLAN.md`](../v0.12/PLAN.md).

- **Q11:** o Assertiva rodou também com execução (`audit --execute`, cobertura medida) numa revisão intermediária da rodada (CP11 em [`EXECUTION_STATE.md`](EXECUTION_STATE.md); issue Assertiva#18). "Estático" na tabela descreve o que existia na revisão final: nenhuma das ferramentas foi reexecutada nela.
- **Q12:** o piso congelado é `compare` em 17.600 palavras (1,02×, dentro); em 8.800 palavras foi 1,17×, acima de 1,15×, e não decide o critério.
- **V011-GAP-36:** o registro de gaps dava o item como FIXED; a mudança foi revertida em `c9b729c` (texto da limitação acima correto). Estado ativo corrigido para OPEN.

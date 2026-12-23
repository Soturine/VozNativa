# Adendo do plano da v0.22: consolidação

O [plano congelado](PLAN.md) vale para P3 e P4 e não muda. Este adendo cobre o que o mantenedor acrescentou à rodada em 23/12/2026: retomar as capacidades pendentes do mandato de consolidação e diversificar os corpora. Foi commitado antes de baixar qualquer discurso e antes de registrar qualquer atestação histórica.

## Regra de parada

- Cada frente tem uma entrega e um critério. Sem fonte com proveniência e licença verificadas, a frente fecha como `BLOCKED` ou `NOT_RUN`, com o motivo.
- Ocorrência gramatical isolada não vira hipótese. No estrato de fala, só entra em correção um padrão com três ou mais falsos alarmes, ou uma correção automática que estrague texto certo. São no máximo três hipóteses, com duas tentativas cada. O resto fica registrado.
- Nenhuma versão nova depois desta.

## S1: fontes históricas

Abrir a página oficial e os termos de CHLP-HistLing (UFRJ), LHisPB (UEL), PHPB, Hub e Tycho Brahe (Unicamp), e registrar no catálogo o que foi lido, com data. Só vira dado do produto o que tiver licença ou domínio público demonstrável. **Acesso público não é licença.**

## A3: atlas histórico e regional

- **Fonte:** Beaurepaire-Rohan, *Diccionario de vocabulos brazileiros*, 1889. O autor morreu em 1894, então a obra está em domínio público. O dicionário indica a província de cada vocábulo regional.
- **Entrada no conjunto:** só o verbete com a mesma marca de província em duas digitalizações independentes (Bibliothèque Sainte-Geneviève e New York Public Library), e lido um a um. O sentido é redigido pelo projeto.
- **O que a atestação diz:** um lexicógrafo registrou a forma, com aquele sentido, naquela província, em 1889. Não diz frequência, exclusividade nem uso atual. Por isso `share` é nulo e `suggest` se abstém.
- **Testes:** contrato, abstenção, período e o sentido da época.
- **Critério:** nenhuma opção de `suggest` muda, e um texto sem período pedido recebe a mesma resposta de antes.

## A4: gíria e vocabulário por período e sentido

O mesmo conjunto traz formas que tinham outro sentido em 1889, como "garimpeiro" e "chimarrão". Num texto ambientado em época antiga, `regional check` passa a mostrar o sentido registrado naquela época. Sem período antigo pedido, nada aparece. O léxico de gíria continua sem gerar nenhuma forma.

## O1: oralidade

- **Fonte:** discursos de plenário da Câmara dos Deputados, transcritos pela taquigrafia e não revistos pelo orador. O termo de uso (item 29) declara as informações em domínio público, com citação da fonte.
- **Conjuntos:** `speech-2024` é desenvolvimento, lido sinal por sinal. `speech-2023`, com outras pessoas e outro ano, só é lido na conferência. A regra está em `scripts/v022_build_speech_corpora.py`.
- **Medidas:** sinais no texto publicado, erros injetados, gênero inferido e edições do planner.
- **Código congelado para este estrato:** o commit deste adendo.

### Conferência de `speech-2023`, uma vez

1. Erros injetados: nenhum tipo cai.
2. Sinais no texto publicado: nenhum deslize real se perde e os falsos alarmes não aumentam.
3. Nos corpora de desenvolvimento antigos, nenhum tipo injetado cai e nenhum deslize real lido antes some.

Se nenhuma correção sair do `speech-2024`, a conferência só descreve o estrato, com o código atual.

## G1, C1, V1: gêneros, comunidades e voz autoral

- **G1:** o catálogo de gêneros ganha entradas só quando a leitura dos corpora mostrar uma decisão de edição que as entradas atuais não cobrem.
- **C1:** os termos dos packs de comunidade são contados nos corpora datados do projeto. A contagem é de superfície e não autoriza geração.
- **V1:** sem mudança de produto prevista. Preservar a voz depende da revisão humana cega (H1).

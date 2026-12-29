# Licenciamento e inventário de terceiros

**Estado:** o VozNativa é licenciado sob **MIT** ([`LICENSE`](../../LICENSE)) desde a v0.6.0, por decisão do mantenedor (§1). Este documento registra o que a licença cobre e as licenças de materiais de terceiros, que continuam valendo separadamente. Até a v0.6.0 o repositório não tinha licença; esta página nasceu como a proposta que levou à decisão.

## 1. Licença do VozNativa (decisão do mantenedor, v0.6.0)

**MIT** (`LICENSE`), para o material original do projeto. Todos os commits até `106fd50` têm um único autor (Rafael Souza) e nenhum arquivo copiado de terceiros foi encontrado no repositório. O MIT permite inclusive uso comercial por terceiros; isso não muda as restrições dos materiais abaixo.

| Material | Licença | Observação |
|---|---|---|
| Código original (`voznativa/`, `scripts/`, `evals/*.py`) | MIT | |
| Documentação e referências originais (`docs/`, `references/`, `SKILL.md`, `README.md`) | MIT | citações bibliográficas são referências, não cópias |
| Exemplos próprios (`examples/`) | MIT | candidatas fixas escritas para o projeto; saídas registradas de modelo em `examples/README.md` |
| Dados próprios (`voznativa/data/*`, casos de eval e benchmark sintéticos) | MIT | escritos para o projeto; nenhum texto de corpus |
| Packs de evidência (`voznativa/data/regional_packs/`, packs temporais e de comunidade) | MIT para a curadoria | **fatos e contagens** de fontes citadas; nenhum texto das fontes é reproduzido |
| Corpora externos | licença de cada fonte (tabela §3) | o VozNativa não os redistribui; a política por operação está em `voznativa/corpus/policy.py` (v0.6.0) |
| Derivados de corpora (estatísticas, índices) | condicionados à licença da fonte | publicados só quando a política permite `EXPORT_STATISTICS` |
| Listas de palavras contadas (`voznativa/data/plurals_pt_br.json`, `voznativa/data/period_words_pt_br.json`, `voznativa/data/real_words_pt_br.json`, `voznativa/data/typo_signs_pt_br.json`) | MIT para a seleção | só formas de palavras, contadas em livros do Project Gutenberg e na Wikipédia em português (CC BY-SA), ou escolhidas à mão entre as palavras da Wikipédia, das entradas portuguesas do Wikcionário em inglês (CC BY-SA, extraídas por kaikki.org), de textos publicados e de perguntas de fórum; nenhuma frase das fontes; a fonte está dita em cada arquivo |
| Modelos externos | licença de cada modelo | nenhum é distribuído |
| Skills de terceiros usadas em benchmark | licença de cada skill | buscadas por commit em tempo de execução, nunca versionadas |
| Relatórios de avaliação e saídas de ferramentas (`evals/assurance/runs/`, `benchmarks/runs/`) | MIT para o registro | contêm saídas de modelos e ferramentas sobre textos do projeto; sem texto de corpus |

O uso não comercial pelo mantenedor não elimina direitos autorais, privacidade ou termos de acesso das fontes.

## 2. Regra de separação

Código, corpora, modelos e datasets têm licenças independentes. A licença do VozNativa **nunca** se estende a material de terceiros, e material de terceiros só entra no repositório quando:

1. a licença foi verificada na fonte oficial, com data;
2. a redistribuição é permitida para o uso pretendido;
3. a atribuição exigida está no `NOTICE` ou junto do artefato.

Hoje **nenhum** texto, léxico, modelo ou dataset de terceiros está incluído no repositório. As duas listas de palavras contadas do quadro acima são estatística de uso feita pelo projeto, e não cópia de um léxico.

## 3. Inventário (verificado em 2026-10-19; atualizado em 2026-10-20)

"Verificado" = lido na fonte oficial ou na API da plataforma nesta data. "Reportado" = só em fonte secundária; precisa de checagem antes de uso.

### Corpora

| Fonte | Licença | Status | Consequência para o VozNativa |
|---|---|---|---|
| Corpus Carolina | 1.3 Ada (portal USP): cabeçalho CC BY-NC-SA 4.0. 2.0.1 Bea (card Hugging Face `carolina-c4ai/corpus-carolina`): `cc-by-4.0`, e os cabeçalhos dos arquivos dizem CC BY 4.0. A licença **por documento** varia: no recorte do piloto, 4.824 CC BY, 10 CC BY-SA, 2 CC BY-NC-SA, 1 GFDL (`evals/corpus/carolina-pilot.json`). | Verificado para a 2.0.1 (card e cabeçalhos); conflito com a 1.3 segue | Piloto só de metadados (nenhum texto guardado). Qualquer ingestão de texto teria de filtrar por licença de documento e atribuir; BY-SA e GFDL impõem a mesma licença a derivados. |
| Stack Overflow em português, arquivo público de perguntas e respostas (archive.org) | CC BY-SA 3.0 ou 4.0, dita em cada mensagem | Verificado em 29/12/2026, no próprio arquivo | Só mensagens com a licença escrita. Serve para medir o `diagnose`; o texto fica fora do Git, e o repositório guarda contagens e o programa que colhe. |
| C-ORAL-BRASIL I | CC BY-NC-SA 4.0 | Reportado (arXiv 2110.15731) | Uso não comercial; derivados sob a mesma licença. Centrado em Belo Horizonte/MG: não representa fala nacional. |
| CORAA ASR v1.1 | CC BY-NC-ND 4.0 | Reportado (documentação CORAA) | Sem derivados redistribuíveis; só estatística interna. |
| NURC-SP Corpus Mínimo | CC BY-NC-ND 4.0 | Reportado (2022, Portulan CLARIN) | Idem. Licença do NURC-SP Audio Corpus (2024) não verificada. |
| Projeto SP2010 | **Não encontrada** | Lacuna | Contatar GESOL-USP antes de qualquer uso. |
| ALiB | Publicações com direitos autorais; dataset aberto não identificado | Lacuna | Usado só como referência bibliográfica: o pack `br-norte-lex-mandioca` (v0.5.0) guarda formas, contagens e proporções publicadas por Romano (2020), com citação; nenhum texto do atlas ou do artigo é reproduzido. |
| ALIP (Iboruna, UNESP) | Sem licença definida; uso acadêmico com cadastro (CORAA, arXiv 2110.15731) | Reportado, não verificado no site | Não usar até haver termos de uso verificados. |
| PHPB | Termos não localizados | Lacuna | Diacrônico; fora do escopo de packs atuais. |

### Modelos (candidatos para trilhas opcionais)

| Modelo | Licença (card HF) | Status |
|---|---|---|
| `neuralmind/bert-base-portuguese-cased` (BERTimbau) | MIT | Verificado |
| `PORTULAN/albertina-900m-portuguese-ptbr-encoder` | "other" (ler a licença no repositório do modelo) | Verificar texto |
| `PORTULAN/gervasio-7b-portuguese-ptbr-decoder` | MIT | Verificado |
| `TucanoBR/Tucano-2b4` | Apache-2.0 | Verificado |
| `StyleDistance/mstyledistance` | MIT | Verificado |
| `maritaca-ai/sabia-7b` | campo ausente no card; fontes secundárias citam a licença LLaMA-1 (pesquisa) | Não usar sem verificação |
| `ruanchaves/bert-base-portuguese-cased-assin2-entailment` (NLI testado na v0.3.0) | **nenhuma declarada** no card; pesos em pickle | Usado só num experimento isolado em contêiner, sem redistribuir; rejeitado como gate |
| spaCy `pt_core_news_sm` 3.8.0 (testado na v0.3.0) | CC BY-SA 4.0 (spaCy em si: MIT) | Verificado. Não adotado; adotar exigiria tratar a licença ShareAlike do modelo |

### Datasets e ferramentas

| Recurso | Licença | Status |
|---|---|---|
| ASSIN2 (`nilc-nlp/assin2`) | `unknown` no card | Lacuna: não redistribuir; uso em pesquisa só após verificação |
| XFORMAL (`Elbria/xformal-FoST`) | repositório sem licença | Lacuna |
| NILC-Metrix | AGPL-3.0 | Verificado (GitHub). Não incorporar ao código; só como ferramenta externa opcional, em processo separado. |

### Skills e projetos comparados

| Projeto | Licença | Uso no VozNativa |
|---|---|---|
| blader/humanizer (`8c307f3`) | MIT | Estudado; nada copiado. |
| phuryn/work-humanizer (`0a90657`) | MIT | Estudado; benchmark do autor tratado como hipótese externa. |
| fabricioctelles/skills `humanizar` | Apache-2.0 (com NOTICE) | Estudado; nada copiado. Cópia exigiria preservar NOTICE. |
| mackswendhell/humanizer-pt-br | MIT | Estudado; nada copiado. |
| gabrielkashimarki/humanizer-ptbr | **sem licença** | Não reutilizar nada. |
| Emulate-1 | API proprietária | Só como sistema de comparação via API; nada embarcado. |

### Skills de terceiros usadas como braços de benchmark (v0.5.0)

Buscadas por commit no momento da execução para `benchmarks/.cache/` (ignorado pelo Git); **nunca** copiadas para o repositório.

| Skill | Commit | Licença |
|---|---|---|
| blader/humanizer | `0ef9fe5` | MIT |
| phuryn/work-humanizer | `0a90657` | MIT |
| fabricioctelles/skills `humanizar` | `ec4099f` | Apache-2.0 |

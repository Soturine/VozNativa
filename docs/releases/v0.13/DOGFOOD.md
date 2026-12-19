# Dogfood recíproco da rodada integral (CP10)

> 19/12/2026, candidata `2066828` (`evolution/integral-voznativa-v1`) contra a base `ac3b74e` (`main`). Cada ferramenta rodou de um **clone de revisão commitada**, instalada num venv próprio na pasta de evidência (`../v012-integral-evidence/dogfood/`), nunca globalmente. As pastas locais do Engine e do Framework tinham trabalho de outra sessão: não foram tocadas. Nenhuma conclusão de uma ferramenta é atribuída a outra. Exemplos de reprodução inventados, sem texto privado.

| Trilha | Revisão | Natureza | Estado |
|---|---|---|---|
| **Derivanta Engine** → VozNativa | `81be3ca` (branch M4, commitada) | inspeção estática; não executa nada | `CLI_EXECUTED_STATIC` |
| **Assertiva** → VozNativa | `2618d95` (`main`, 0.10.1) | auditoria executável de testes e do wheel | `AUDIT_EXECUTED` |
| **Derivanta Framework** → VozNativa | `acb8481` (`main`) | orientação de agente host | `REAL_HOST_EXECUTED` |
| **VozNativa** → Assertiva | `2618d95` | 888 frases pt-BR dos relatórios | `CLI_EXECUTED` |

## Derivanta Engine → VozNativa

`inspect --maintainability --format json` na **mesma pasta física**, base e candidata; `compare`: `COMPARABLE`, 273 persistentes, 20 novos, 1 ausente. Triagem dos 21:

| Achado | Quantos | Decisão |
|---|---|---|
| Lista de caminhos de evidência (`scripts/ci_evidence.py`) aparece como NOVO + AUSENTE na mesma linha | 1 + 1 | **Achado real, indireto.** A lista mudou entre as versões (entrou a v0.12) e por isso a identidade da tabela mudou. Conferindo o porquê, a fila desta rodada (`docs/releases/v0.13/EXECUTION_STATE.md`), que vai receber o registro da CI final, **não estava registrada** como evidência: a lição V011-GAP-30 de novo. Registrada antes da CI, com teste que falha sem a mudança |
| Tabela de operações repetida em `evals/test_corpus_policy.py` | 1 | Duplicação real que eu introduzi; uma constante só |
| Outras tabelas repetidas (scripts de experimento × testes) | 3 | Mantidas: o teste fixa a lista de propósito, e o script de experimento não é produto |
| Complexidade acima do limiar (`_negation_shape` 19, `_marker_replaces_a_word` 23, `_resolve_alerts` 24, `docx._package_report` 39, `cmd_docx` 17 e scripts) | 12 | Indicador de refatoração, não defeito. Não refatorado: mudaria código coberto pelo gate sem ganho medido |
| Classes de teste "não referenciadas" (`Control`, `Encodings`, `NeverEdited`…) | 6 | **Falso positivo do Engine, já declarado como limite** (M4, F-M4-06): a ancestralidade sai do arquivo (base `Fixture` importada de outro módulo de teste) e o achado sai `UNKNOWN_DYNAMIC`, hipótese, nunca "provavelmente morto". Reproduzido com 3 arquivos inventados: a classe com base importada é marcada, a com base local não. Uma classe da mesma família (`Prefixes`) só escapou porque o nome aparece num comentário de outro arquivo |

**Retorno ao Engine** (issues [#11](https://github.com/Soturine/Derivanta-Engine/issues/11) e [#12](https://github.com/Soturine/Derivanta-Engine/issues/12), abertas com autorização do mantenedor; nenhuma mudança no repositório, que tem trabalho de outra sessão): (1) a base importada está num arquivo que o próprio Engine leu; resolver a ancestralidade dentro dos arquivos analisados tiraria esses 6 sem perder o limite para bases realmente externas; (2) editar uma tabela repetida produz o par NOVO + AUSENTE em vez de algo como `UPDATED`, o que se aproxima da ideia aberta M2-I-004 do próprio Engine.

Os 6 falsos positivos foram **confirmados por execução** pela Assertiva (abaixo): a coleta nativa rodou essas classes.

## Assertiva → VozNativa

`audit --execute` na candidata, duas vezes, com o mesmo clone e o mesmo venv do projeto:

| | 1ª execução | 2ª execução |
|---|---|---|
| Ambiente do projeto | sem `PyYAML` (**erro meu**: o venv tinha só `setuptools`, `wheel` e `pytest`; o projeto declara `PyYAML>=6.0`) | com `PyYAML` |
| Suíte nativa (unittest, cópia isolada) | `FAIL`: 61 erros de coleta, 470 falhas | **`PASS`** (2.318 invocações) |
| Wheel: build, install, import | `PASS` | `PASS` |
| Fechamento de dependências | `UNKNOWN` (PyYAML indisponível offline) | `PASS` |
| Testes contra o wheel instalado | `NOT_RUN` | `NOT_RUN` |
| Achados | 2 `high`, 1 `medium`, 4 `info` | só `info` |

O que a 1ª execução mostrou sobre a Assertiva:
- **Certo:** a seção de ambiente diz que 1 distribuição declarada não está instalada (`PyYAML`) e que instalar exige consentimento (`--provision`).
- **Faltou ligar os fatos:** os achados de topo (`NATIVE_TESTS_FAILING`, `NATIVE_COLLECTION_ERRORS`, ambos `high`) não citam essa ausência nem trazem recomendação. Quem lê o topo vê "o projeto tem 470 testes falhando".
- **Defeito reproduzido (A1):** as 48 falhas `ModuleNotFoundError: No module named 'yaml'` saíram `INFRASTRUCTURE` (a conclusão certa) com a base errada: "a falha nomeia o ambiente (eNotFound)". O padrão de erro de rede `ENOTFOUND` (DNS), sem limite de palavra e sem diferenciar maiúsculas, casa com o meio de "Modul**eNotFound**Error" e também de "Fil**eNotFound**Error". Reproduzido com falhas inventadas: um `FileNotFoundError` levantado em código de produto (`src/ledger/loader.py:12`) sai `INFRASTRUCTURE` em vez de `PRODUCT`, ou seja, um defeito do produto atribuído ao ambiente. Controle: `KeyError` no mesmo lugar sai `PRODUCT`; `getaddrinfo ENOTFOUND` real continua `INFRASTRUCTURE`.

Os testes contra o wheel ficaram `NOT_RUN` nas duas execuções, e a ferramenta declara o limite ("só build, install e import foram verificados"). A causa está no código da Assertiva: o estágio de artefato só conhece o executor pytest, e o VozNativa declara unittest (a CI roda `python -m unittest discover`). É uma lacuna de capacidade, não uma alegação falsa.

Convergência com o Engine: o achado informativo `TEST_CLASS_COLLECTION_UNKNOWN` lista as mesmas classes de base importada, e a coleta nativa as executou.

**Retorno à Assertiva** (issues [#21](https://github.com/Soturine/Assertiva/issues/21), [#22](https://github.com/Soturine/Assertiva/issues/22) e [#23](https://github.com/Soturine/Assertiva/issues/23), abertas com autorização do mantenedor; nenhuma mudança no repositório): (A1) limite de palavra no padrão `ENOTFOUND`; (A2) ligar o achado de falhas de topo à dependência declarada ausente que a própria seção de ambiente já conhece; (A3) usar no estágio de artefato o executor que o projeto declara (unittest), como a execução nativa já faz.

## Derivanta Framework → VozNativa

Uma sessão real do Claude Code (Sonnet, só ferramentas de leitura, US$ 0,64, 27 turnos), com a Skill instalada pelo instalador do próprio Framework (`scripts/install_skill.py`, 401 arquivos) sobre uma cópia da candidata, com pedido explícito. A Skill foi ativada; leu `workflows/AUDIT.md` e `WORKFLOW_ROUTING.md`; não abriu `_framework/`. O agente declarou que não executou nada e que os números citados são do projeto, não observados por ele.

| Ação proposta | Avaliação |
|---|---|
| 1. Juiz fora do caminho padrão; medir o juiz em texto real, passando pelo juiz os casos "sem sinal" do R9 | **Procede e é barata.** É a primeira taxa de falso aceite do juiz em texto real; entra na fila |
| 2. Fluxo da Skill garantido por mecanismo; antes, contar nas 180 execuções gravadas quantas entregas editadas não têm `compare` | Procede como medição sobre dados já gravados; o mecanismo depende do host |
| 3. Caminhos da v0.13 fora de `EVIDENCE_PATHS` | **Procede, e é o mesmo achado da triagem do Engine, alcançado por outro caminho.** Corrigido nesta etapa |
| 4. Circularidade de autoria (rótulos, oráculos e juízes do mesmo agente) | Procede; depende de uma pessoa fora da autoria (I-14, bloqueado) |
| 5. Medir os gates em texto que nunca serviu para ajustá-los | Procede em parte: o corpus literário novo foi medido primeiro com o código congelado (593/598 em `256190d`, antes de qualquer ajuste); o agente não leu essa seção. Depois disso ele virou desenvolvimento: a correção de negação saiu de duas faltas dele, com o R9 de 427 textos como controle. Falta um conjunto novo, nunca usado, medido com o código congelado |

Conta como achado do Framework: a Skill foi ativada e guiou a auditoria.

## VozNativa → Assertiva

As 888 frases pt-BR do catálogo de relatórios da Assertiva (`assertiva/report_i18n.py`), cada uma diagnosticada e planejada: **0 diagnósticos e 0 planos de edição**. Para não ler um resultado limpo como prova, as frases de 4 ou mais palavras foram agrupadas em 9 textos (951 palavras) e passaram pela campanha offline do R9: 30 de 30 perturbações classificadas certo (negação acrescentada e retirada, frase apagada, Unicode decomposto). Num dos textos, o plano sugere variar a abertura de frases: é efeito da colagem, já que várias frases independentes começam com o marcador `{n}`, lido como a palavra "n". Duas notas `UNCERTAIN` de mudança de tempo verbal vêm da mesma colagem e não levam a edição. Nada a corrigir na Assertiva por este lado.

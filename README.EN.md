<div align="center">

# VozNativa

**Rewrites Brazilian Portuguese without changing what you said.**

[Leia em português](README.md) | [See it working](https://soturine.github.io/VozNativa/en/) | [Install](#install) | [How it works](#how-it-works) | [Results](#results) | [Limits](#limits)

<a href="https://soturine.github.io/VozNativa/en/"><img src="site/demonstracao.gif" width="820" alt="A corporate text in Portuguese with two empty phrases. The phrases are struck out and disappear; the date, the negation and the amount stay marked and do not change."></a>

</div>

Ask a model to improve an e-mail and it does. Now and then, "não pode ultrapassar" (must not exceed) turns into "pode chegar a" (may reach), and nobody notices.

VozNativa removes the phrases that give model text away, keeps the author's voice and **checks the rewrite before delivering it**: numbers, dates, amounts, negations, conditions, names and quotations. If the new version damages one of them, it is rejected. If no version passes, you get the original back.

It is an **Agent Skill** (Claude Code, Codex, Gemini CLI and any agent that reads `SKILL.md`) and a **Python package with a command line**. It works on Brazilian Portuguese only. This page and the site are the only parts in English.

## One minute

```bash
git clone https://github.com/Soturine/VozNativa.git
cd VozNativa
python -m pip install .
voznativa demo
```

`demo` needs no model, no key and no network. Then break a rewrite on purpose:

```bash
voznativa compare examples/quickstart/original.txt examples/quickstart/candidata-ruim.txt    # rejected: the negation is gone
```

| The rewrite says | Answer | Why |
|---|---|---|
| "…**não pode** passar de R$ 12.000,00" (must not exceed) | nothing found; a judge is missing | the facts are there, but that does not prove the meaning is the same |
| "…**pode** passar de R$ 12.000,00" (may exceed) | rejected | the negation is gone |
| "O relatório **vai até** sexta-feira" (the report runs until Friday) | goes to review | the action of sending is gone |

## Install

Python 3.11 or newer and one required dependency, PyYAML. The package is not on PyPI yet.

| Agent | How to install the Skill | Tested end to end |
|---|---|---|
| Claude Code | `git clone https://github.com/Soturine/VozNativa.git ~/.claude/skills/voznativa` | yes, in every round |
| Codex | `git clone https://github.com/Soturine/VozNativa.git ~/.agents/skills/voznativa` | [status by agent](docs/guide/AGENT_SKILL.md) (in Portuguese) |
| Gemini CLI | `gemini skills install https://github.com/Soturine/VozNativa --consent` | no |

These commands install the `main` branch, which is the current release candidate. The latest stable version is [0.10.0](https://github.com/Soturine/VozNativa/releases/tag/v0.10.0).

## How it works

```mermaid
flowchart LR
  T[Text and request] --> R[Reads the context]
  R --> L[Marks what is fixed]
  L --> P{Anything to change?}
  P -->|no| N[Returns it as is]
  P -->|yes| E[The model writes]
  E --> C[Checks]
  C -->|failed| E
  C -->|none passed| O[Returns the original]
  C -->|clean| J[Judge or person]
```

The central decision is not to trust a model to judge its own work. An inventory of the original (the *ledger*) holds amounts, negations, conditions and quotations. The rewrite is compared with it by deterministic rules, which give the same answer every time and cost no model call. The model that wrote a text cannot approve it.

| Part | Where |
|---|---|
| context | [`voznativa/router.py`](voznativa/router.py) |
| amounts, names and quotations | [`voznativa/spans.py`](voznativa/spans.py) |
| checker | [`voznativa/compare.py`](voznativa/compare.py) |
| diagnosis | [`voznativa/diagnose.py`](voznativa/diagnose.py) |
| rewriting cycle | [`voznativa/engine.py`](voznativa/engine.py) |
| rules the agent follows | [`SKILL.md`](SKILL.md) |

You choose how much it may touch: `PRESERVE` and `REVIEW` change nothing, `PROOFREAD` fixes only formal errors without a model, `POLISH` works on style, `ADAPT` takes the text to another channel or length, and `CREATE` writes only from the sources you hand over.

It also keeps old spelling in old texts, uses a regional word only when a dated source records it there, rewrites Word files in a copy, with tracked changes if you want to accept or refuse each one, puts comments over the words in Word files, reads PDFs, puts comments over the words they are about in a copy, and finds hidden characters.

## Results

Each version fixes its plan and criteria before the change and is tested **once** on texts the project had never read. **What does not pass leaves the product, and the record stays.**

| Measured on new text | Before | After | Version |
|---|---|---|---|
| words in footnotes open to correction, in 39 public Word files | 0 of 2,509 | 2,491 of 2,509 | [0.101](docs/releases/v0.101/AUDIT.md) |
| false warnings in articles: all the warnings, and only those marked `firm` | 14 of 322 | 3 of 194 | [0.100](docs/releases/v0.100/AUDIT.md) |
| words open to correction in 40 public Word files | 74% | 97% | [0.99](docs/releases/v0.99/AUDIT.md) |
| common slips put into published sentences that the program points at, of 1,379 | 754 | 861 | [0.87](docs/releases/v0.87/AUDIT.md) |
| slips of hurried writing that the program points at, of 1,044 | 203 | 804 | [0.88](docs/releases/v0.88/AUDIT.md) |
| words without their accent that the program points at in forum text, of 10,981 | 9,194 | 10,105 | [0.89](docs/releases/v0.89/AUDIT.md) |
| slips of writing as one speaks that the program points at, of 1,036 | 372 | 761 | [0.90](docs/releases/v0.90/AUDIT.md) |
| false warnings on published texts, among those read | 27 of 351 | 21 of 344 | [0.91](docs/releases/v0.91/AUDIT.md) |
| agreement slips put into right sentences that the program points at, of 2,000 | 555 | 1,583 | [0.92](docs/releases/v0.92/AUDIT.md) |
| false warnings in scientific articles (no better) | 33 of 238 | 39 of 256 | [0.98](docs/releases/v0.98/AUDIT.md) |
| right summaries that the program fails, of 773 | 273 | 133 | [0.83](docs/releases/v0.83/AUDIT.md) |
| accusations the agent leaves told as facts, in 154 summaries | 12 | 4 | [0.82](docs/releases/v0.82/AUDIT.md) |
| questions about registered exams the agent gets right: with web search only, and with the Skill called | 14 of 30 | 30 of 30 | [0.84](docs/releases/v0.84/AUDIT.md) |
| sentences the agent changes without need in 136 summaries that were already right | 804 | 381 | [0.80](docs/releases/v0.80/AUDIT.md) |
| right findings of "chego as 8h" and "por ai" | none before | 113 of 120 | [0.78](docs/releases/v0.78/AUDIT.md) |
| right findings of "não sei porque", "a cidade que eu moro", "os mesmo critérios" and "cuja foi premiada" | none before | 228 of 238 | [0.77](docs/releases/v0.77/AUDIT.md) |
| right findings of "sua mensagens", "bastante pessoas", "embora ele é" and "as milhares" | none before | 219 of 225 | [0.75](docs/releases/v0.75/AUDIT.md) |
| right findings of "quanto a história do bairro", "há 20 km", "tão pouco" and "foi entregado" | none before | 170 of 177 | [0.74](docs/releases/v0.74/AUDIT.md) |
| a word traded for its opposite in a rewrite, and pointed at | 493 of 1,609 | 1,434 of 1,609 | [0.73](docs/releases/v0.73/AUDIT.md) |
| right findings of "casos onde", "foi eu que", "que você gosta" and "mal educada" | none before | 148 of 155 | [0.72](docs/releases/v0.72/AUDIT.md) |
| right findings of hyphens, the place of the pronoun and the comma between subject and verb | none before | 283 of 286 | [0.70](docs/releases/v0.70/AUDIT.md) |
| right findings of missing accents and misspellings ("voce", "excessão") | none before | 323 of 333 | [0.69](docs/releases/v0.69/AUDIT.md) |
| right findings of "bom censo", "a medida que", "devem haver", "dois pão" and the like | 39 warnings, 36 without the right form | 259 of 269 | [0.68](docs/releases/v0.68/AUDIT.md) |
| right findings of "se ele propor", "tinha chego", "cujo o", "das 8h as 18h" and thirteen other slips | none before | 438 of 441 | [0.66](docs/releases/v0.66/AUDIT.md) |
| right findings of "esta sendo", "mais ele não", "nada haver", "derrepente" and four other slips | none before | 368 of 379 | [0.65](docs/releases/v0.65/AUDIT.md) |
| right findings of "ainda sim", "graças as doações", "os alunos tem" and five other slips | none before | 464 of 481 | [0.64](docs/releases/v0.64/AUDIT.md) |
| summaries and messages that fail the check, with invented values still caught | 50 of 366 | 41 of 366 | [0.63](docs/releases/v0.63/AUDIT.md) |
| two people traded one for the other in a summary, and pointed at | 38 of 155 | 95 of 155 | [0.62](docs/releases/v0.62/AUDIT.md) |
| numbers put in the place of another of the source, and pointed at | 348 of 510 | 409 of 510 | [0.61](docs/releases/v0.61/AUDIT.md) |
| points to check in a requested summary, median text | 6 | 4 | [0.59](docs/releases/v0.59/AUDIT.md) |
| summaries asked about words that traded sides | 191 of 514 | 22 of 514 | [0.58](docs/releases/v0.58/AUDIT.md) |
| right findings of four common slips of student writing | none | 388 of 392 | [0.57](docs/releases/v0.57/AUDIT.md) |
| replies that deny the comparison the session ran | 26 of 268 | 0 of 274 | [0.56](docs/releases/v0.56/AUDIT.md) |
| paragraphs of a PDF that come out whole | 2,493 of 3,184 | 3,005 of 3,184 | [0.55](docs/releases/v0.55/AUDIT.md) |
| a name swapped for another in a summary: the failure says which name is wrong | 2 of 120 | 103 of 120 | [0.53](docs/releases/v0.53/AUDIT.md) |
| a claim of the news the summary turns around, rejected | 68 of 95 | 82 of 95 | [0.52](docs/releases/v0.52/AUDIT.md) |
| hurried requests in which the agent used the Skill | 104 of 128 | 117 of 128 | [0.50](docs/releases/v0.50/AUDIT.md) |
| answers of the Skill that quoted a status or an alert code to the person | 96 of 144 | 1 of 144 | [0.49](docs/releases/v0.49/AUDIT.md) |
| e-mails, summaries and plain-language explanations with a factual error, written by an agent with the Skill | 14 of 72 | 2 of 72 | [0.42](docs/releases/v0.42/AUDIT.md) |
| old texts in which the Skill looks up the spelling of the period before correcting | 2 of 20 | 20 of 20 | [0.41](docs/releases/v0.41/AUDIT.md) |
| a word deleted from a quotation that crosses paragraphs, noticed | 0 of 153 | 153 of 153 | [0.39](docs/releases/v0.39/AUDIT.md) |
| a month swapped for another, noticed | 9 of 60 | 58 of 60 | [0.39](docs/releases/v0.39/PLAN_VALUES.md) |
| quotations changed by the automatic correction | 25 of 124 | 0 of 124 | [0.25](docs/releases/v0.25/AUDIT.md) |

The full table is in the [Portuguese README](README.md#resultados). There are more than 2,000 tests, run on Linux and Windows with Python 3.11, 3.12 and 3.13.

The texts are new, but the project itself chose how to collect them, and most of them are news. This shows that the code does what it promises. It does not show that readers prefer the result.

## Limits

- **It does not prove that the meaning is the same.** When nothing is found, the answer is still "a judge is missing".
- **It is strict.** On texts from a small model, the checker refuses about one rewrite in three, and most of the refused ones are good. You get the original instead of a risk.
- **Some warnings are false.** On published texts, 6% were wrong in the last reading ([0.91](docs/releases/v0.91/AUDIT.md)). In scientific articles the rate changes a lot from one reading to the next: 10% in [0.98](docs/releases/v0.98/AUDIT.md) and 4% in [0.100](docs/releases/v0.100/AUDIT.md). Each warning says in `trust` how often its kind was wrong; in text nobody revised, about 1% ([0.93](docs/releases/v0.93/AUDIT.md)).
- **It is not a spell checker** and does not promise to pass an AI detector.
- **It sends your text to nobody** on its own. If you connect an external model, the text goes to that model.
- **PDF** has no OCR and no layout editing. **Word** covers the text of the body, also around italics, notes and citations, and the footnotes; the citation, the call of a note and tracked changes stay untouched. A paragraph with a tab, an image or an equation does not change.
- **It is a release candidate.** Version 1.0 still needs two things code cannot provide: a blind human review and a test set written by someone outside the project.

## License

[MIT](LICENSE) for the code, the documentation and the examples. Third-party corpora keep their own licenses, and no corpus text is distributed here.

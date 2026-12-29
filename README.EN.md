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

It also keeps old spelling in old texts, uses a regional word only when a dated source records it there, rewrites Word files in a copy, with tracked changes if you want to accept or refuse each one, puts comments over the words in Word files and PDFs, knows the rules of each edition of Enem and other Brazilian entrance exams, and finds what is hidden: odd characters, and sentences in white letters or off the page, which the agent is told not to obey.

## Results

Each version fixes its plan and criteria before the change and is tested **once** on texts the project had never read. **What does not pass leaves the product, and the record stays.**

| Measured on new text | Before | After | Version |
|---|---|---|---|
| sentences hidden in public Word and PDF files, to give orders to whoever reviews with an AI, that the program finds | none before | 196 of 196 | [0.108](docs/releases/v0.108/AUDIT.md) |
| doubts the agent tells in its answer and also puts in a comment of the Word file | 2 of 6 | 14 of 16 | [0.107](docs/releases/v0.107/AUDIT.md) |
| words in footnotes open to correction, in 39 public Word files | 0 of 2,509 | 2,491 of 2,509 | [0.101](docs/releases/v0.101/AUDIT.md) |
| words open to correction in 40 public Word files | 74% | 97% | [0.99](docs/releases/v0.99/AUDIT.md) |
| false warnings in scientific articles (no better) | 33 of 238 | 39 of 256 | [0.98](docs/releases/v0.98/AUDIT.md) |
| false warnings on published texts, among those read | 27 of 351 | 21 of 344 | [0.91](docs/releases/v0.91/AUDIT.md) |
| slips of hurried writing that the program points at, of 1,044 | 203 | 804 | [0.88](docs/releases/v0.88/AUDIT.md) |
| questions about registered exams the agent gets right: with web search only, and with the Skill called | 14 of 30 | 30 of 30 | [0.84](docs/releases/v0.84/AUDIT.md) |
| right summaries that the program fails, of 773 | 273 | 133 | [0.83](docs/releases/v0.83/AUDIT.md) |
| accusations the agent leaves told as facts, in 154 summaries | 12 | 4 | [0.82](docs/releases/v0.82/AUDIT.md) |
| sentences the agent changes without need in 136 summaries that were already right | 804 | 381 | [0.80](docs/releases/v0.80/AUDIT.md) |
| a word traded for its opposite in a rewrite, and pointed at | 493 of 1,609 | 1,434 of 1,609 | [0.73](docs/releases/v0.73/AUDIT.md) |
| paragraphs of a PDF that come out whole | 2,493 of 3,184 | 3,005 of 3,184 | [0.55](docs/releases/v0.55/AUDIT.md) |
| e-mails, summaries and plain-language explanations with a factual error, written by an agent with the Skill | 14 of 72 | 2 of 72 | [0.42](docs/releases/v0.42/AUDIT.md) |

[All the measurements](docs/evaluation/RESULTS.md) are in the documentation, in Portuguese. There are more than 2,000 tests, run on Linux and Windows with Python 3.11, 3.12 and 3.13.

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

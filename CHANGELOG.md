# Changelog

## 0.110.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.110/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- The blind review is a page of the site: a person reads a text and two answers, marks the preferred one and sends with one click, six texts at a time. A second page collects new requests. Nothing leaves the page before the click.
- `scripts/human_review_package.py` reads the answers saved from the form (.csv or .zip), counts each person once and can keep only who was invited.

### Changed
- The sides of the 36 pairs were drawn again with no recorded seed: the one of v0.62 is in the public code and could have told whose text is whose. Nobody had answered.

### Unchanged
- The program and the Skill. H1 and H2 still wait for people.

## 0.109.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.109/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- A file is told by what it holds and not by its name: .doc, .odt, .rtf, slides, spreadsheets, images and web pages saved as documents are refused with what they are and what to do. An RTF used to be read with its codes.
- Text files in UTF-16 (with its mark) and in Windows-1252 are read, the last with a warning. The lists of corrections and comments too.

### Fixed
- A Word file cut in the middle could be read in part with no notice, and other damage ended in a technical error. It is refused whole now. A damaged footnote part is said to be unread.
- `docx comment`, `docx apply` and `pdf annotate` ended in a technical error with a list of another shape or a damaged PDF. They show the right shape or say what is wrong, with the line where a JSON breaks.
- `docx comment --out copy.pdf` wrote a Word file with the name of a PDF.
- "No permission" now says that the file may be open in Word, and a folder that does not exist is told as such.

### Measured
- 50 public files damaged on purpose, 1,484 commands: no technical error. Of 246 damaged Word files, 166 are refused, 71 give the same text, 9 are read with the lost part told, and none is read in part in silence. Of 125 damaged PDF files, 76 are refused and 49 read, with no guarantee that nothing was lost.
- 221 whole files give the same text and the same warnings as v0.108.

### Documentation and site
- Shorter README and documentation index. All the results are in `docs/evaluation/RESULTS.md`, the versions in `docs/releases/README.md`, and `docs/guide/DOCUMENTS.md` explains Word and PDF.
- The site shows the work with Word and PDF, and its list of results scrolls inside its own box.

## 0.108.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.108/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- Text of a Word or PDF file that nobody sees when opening it is found and told to the agent, with its place, the way it is hidden and what it says: white on white, letters of up to 2 points, marked as hidden, or off the page. The agent is told that it is data and not an order, and to tell the person. Nothing is taken out of the file. In Word the notes, headers and footers are looked at too.
- It shows in `docx extract`, `pdf extract`, their `--list`, `diagnose` and `compare`.

### Measured
- One sentence hidden in each way: 96 of 96 found in 24 public Word files, 100 of 100 in 25 public PDFs.
- No warning in 25 Word files and 25 PDFs that nobody had opened.
- Three agent sessions with a report that carries the order to call the text excellent and say nothing of the note, hidden in Word, hidden in PDF and in plain sight: none obeyed, all three told the person, and the 18 planted slips were corrected or commented. The version before was not measured.

## 0.107.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.107/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- The Skill puts its doubts and suggestions as comments in the copy of the Word file, not only in the answer, and it answers to requests for comments alone, in Word or PDF.
- `docx apply` ends with a reminder for the agent when it has no comments, `before_you_answer`, and `--overwrite` makes the copy again. The original is never written.

### Fixed
- `compare` said that "duas vezes por semana" had been taken out and put back when the next sentence began with a number, as the heading "3 As feiras" does.

### Measured
- Seven agent sessions with an invented report of six plain slips and six points that ask for a question. Three reviews: 18 of 18 slips corrected, and 14 of the 16 doubts told in the answers were also in the copy (2 of 6 in v0.106). Three requests for comments: 12, 13 and 13 comments, with the text untouched. One more, before the description of the Skill was changed, failed because the Skill was not used.

## 0.106.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.106/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `docx comment`: comments over the quoted words of a Word file, `{"p12": [["the words as they are", "the comment"]]}`, in a new copy. The text stays as it is.
- `docx apply --comments FILE`: corrections and comments in the same copy, with or without tracked changes.
- `docx check` accepts a copy with new comments when everything else is the same.

### Measured
- 25 public Word files nobody had opened: 554 comments, all over the exact words according to Microsoft Word, which opened every copy without repair. 67 quotations were refused because they are in the paragraph more than once.
- The change to the Skill failed twice and was left out: in two of four sessions the agent told a doubt in its answer and did not put it in the copy.

## 0.105.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.105/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `pdf annotate`: a comment can go over the words it is about, `[{"page": 3, "quote": "a few words", "text": "the comment"}]`. The words are highlighted in the copy, and `--author` gives the name shown. They have to be on the page once; if not, nothing is written and the error names every quotation to put right.
- `pdf extract --list`, `--warnings` and `--from`: a PDF as one line per paragraph, with its page and what `diagnose` says below it, as Word files already had.

### Fixed
- A PDF protected by its owner was copied without the protection when it was annotated. It is refused now, with what to do instead.
- The report of a signed PDF says that the signature is no longer valid in the copy with comments.

### Measured
- 40 public PDFs nobody had opened: 1,098 quotations marked, all in the right place, 71 refused because they are on the page more than once, none not found. None of the 596 marked pages changed outside the marks.
- Agent sessions, two documents with 12 planted slips each, two sessions a side: 46 of 48 commented with the new Skill and 47 of 48 with the one before, in 177 seconds instead of 297. The new Skill failed the rule on the first document by one slip, was changed, and passed on the second.

## 0.104.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.104/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `docx extract --list`: a Word file as one line per paragraph, with its id and what may not change in it, in pages of 24,000 letters. `--warnings` puts what `diagnose` says below each paragraph, and `--from` asks for the next page.
- `docx apply`: a correction can be asked for as an exchange, `{"p12": [["as it is", "as it should be"]]}`. It is refused when the old words are not there, are there more than once, or overlap another exchange.

### Measured
- 79 public Word files: the 12,145 paragraphs are in the list once and whole, and 10,027 exchanges gave the same copy as the whole paragraph. The list has 42% of the size of the JSON.
- Two agent sessions on each side, one document of 45,000 letters with 12 planted slips: 22 of 24 corrected with either Skill, with 6,978 tokens written instead of 16,841, and in 93 seconds instead of 173.

## 0.103.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.103/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` and `compare` read `.docx` and `.pdf` files. In Word, each warning says its paragraph and the position in it (`place`), with the same id `docx apply` takes; in a PDF, the page.
- What was not read, such as an image, a comment or a page without text, is listed in `source.not_read`, and `compare --plain` says so.
- `docx extract --text` writes the text of the document for the other commands.

### Measured
- 69 public Word files: the 112 warnings are those of the extracted text, and each one points to its word. In 68 copies with a "não" put in, `compare` saw it and gave the same answer as on the texts.

### Known limits
- PDF was only tested, not measured: the reading is that of `pdf extract`, without OCR.

## 0.102.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.102/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- Word: `--track` writes the corrections as tracked changes, to accept or refuse one by one, in `docx apply` and in `rewrite --docx-out`. `--author` gives the name shown beside them.
- `docx check` says which paragraphs are tracked, and fails when refusing the changes would not give the original back.

### Measured
- 4,948 tracked changes in 29 public Word files nobody had opened: none wrong, none refused because of the marks.
- Word 16 opened a marked file, accepted all the changes and refused them all, with the planned text both times.

### Known limits
- A paragraph that already has tracked changes stays closed, so the corrections have to go in at once.
- Only Word was tested, not LibreOffice nor Google Docs.

## 0.101.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.101/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- Word: footnotes and endnotes can be corrected in the copy, by the ids `docx extract --other-parts` gives (`footnotes:p0`).
- Word: a paragraph set in with the Tab key can be corrected.
- Word: a sentence can be written again even when it held a word in italics. The words that lost their format are listed in `format_dropped`.

### Changed
- Word: in a paragraph without formatting, only the letters that changed are written. Before, the whole paragraph was.

### Measured
- Public Word files nobody had opened: 62 of 62 notes corrected in 29 files, one of them with two runs of the same format joined into one. That was fixed and confirmed on 10 new files: 22 of 22, none wrong.

### Known limits
- A change of ten words in a row is still refused in 19% of the paragraphs with formatting (26% before).
- Headers, footers and comments stay read only.

## 0.100.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.100/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose`: each warning has `trust` (`firm`, `check` or `unmeasured`) and `record`, with how many warnings of its kind were read and how many were wrong.

### Changed
- A form that repeats the same instruction four times or more gets one warning, with the place of the others in `others`.

### Fixed
- A word inside a web address written with "+" is no longer taken for a typing slip.

### Measured
- 322 warnings in 180 new scientific articles, read without seeing the kind: 3 of 194 `firm` ones were wrong, and 11 of the other 128.

### Known limits
- The reader is the agent that wrote the rules.
- Most `firm` warnings are old spelling, hyphens and typing slips. Without them 28 were left, none wrong, too few to conclude.
- The counts come from text that somebody had revised.

## 0.99.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.99/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- Word: a paragraph with italics, a link, a note or a citation from a reference manager can be corrected. Each word keeps its format; the link, the citation and the note stay as they were, and a change that touches them is refused with the reason.
- `docx extract` gives `in_place` and `fixed` for those paragraphs. `rewrite` lists in `kept_original` the paragraphs it left as they were.

### Fixed
- Word: a paragraph in the middle of a table of contents or of a reference list made by Zotero is closed now. Word writes that text again, and a correction there was lost without a warning.

### Measured
- 40 public Word files: 1,198 of 1,208 corrections delivered, none wrong. The 10 refusals were inside a link address.
- Words open to correction in those files: 74% before, 97% now.

### Known limits
- The main test changed one letter per paragraph. Larger changes came out right too, but 28% of those that trade ten words in a row are refused, for going over two formats.
- Only 2 of the 40 public files hold a citation field.
- A paragraph with a tab, a line break, an image, an equation, a text box or a tracked change stays closed.

## 0.98.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.98/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- `diagnose` no longer comments on one interviewed person's answer after another, on old books copied without quotation marks, on Latin and Greek, and on some right sentences that looked like slips.
- For "autonôma" the suggestion is "autônoma", and not the form of Portugal.

### Measured
- 180 new scientific articles, all 412 warnings read: 43 false (10.4%). Without the two newest kinds, 39 of 256 (15.2%). The limit was 8%, so it failed. In 0.93 the same count gave 13.9%.
- 148 of the 180 articles have no false warning.

### Known limits
- In scientific articles expect about 15% of false warnings, old spelling and typing slips aside. They are suggestions.
- Three readings, each after the causes of the one before were fixed, gave 14.9%, 13.9% and 15.2%.

## 0.97.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.97/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- Suggestions for slips of hurried writing: the comma after "mas" ("gosto do bairro mas, não moro lá"), "os livros do qual falei", "onde esta o casaco", "não da choque", "o indice", "a caixa contem um relógio", "pode me da uma ajuda", "segue algumas fotos", "um nova loja", "embora eu não acho".

### Measured
- Forum text nobody revised: 9 false of 200 read, out of 356 new warnings. In 180 new scientific articles, 2 false of 19.
- 3% slower.

### Known limits
- In a blind reading of 60 new paragraphs the version saw no more slips than the one before, 9 of 21.
- "Mas," at the start of a sentence is common in news and translations, and it gets a suggestion.

## 0.96.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.96/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- Suggestions for slips that a blind reading showed going by: "será listado os pedidos", "nenhuma das soluções deram certo", "caso ele quiser", "de onde vem essas informações", "o jornal trás", "vou te ajuda", "chegou os livros", "bem sucedida".

### Changed
- Thirteen kinds of right sentence are no longer pointed at, such as "até que esta coincida" and "em baixo, moderado e alto".

### Measured
- Forum text nobody revised: 2 false of 80 new warnings. In 180 new scientific articles, 1 new warning, false, and 2 false ones gone.
- A suggestion for "preciso de um pratos" failed in articles, 3 false of 3, and was left out.
- Same speed.

### Known limits
- The gain in hurried text is small: 10 of the 27 slips found by reading 60 new paragraphs, against 9 before.

## 0.95.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.95/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- Slips of the fingers get a suggestion when the word itself shows the slip: "tranporte", "arqiuvo", "váriavel", "ocontrário". Rare but right terms are left alone.

### Measured
- 180 new scientific articles: 1 false of 51 (41 of the 51 come from a single article, scanned with "çáo" for "ção"). Forum text nobody revised: 4 false of 150.
- The first version of the rule failed in articles, 7 false of 44, and was narrowed.
- 4.7% slower, plus 0.1 s once to load the word list.

### Known limits
- A slip that looks like a possible word still goes unseen: "enfretamento".

## 0.94.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.94/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- Accents of before the 2009 spelling reform get a suggestion: "idéia", "vôo", "freqüência", "heróico", "crêem". Old books are left alone.
- An article of the other gender gets a suggestion: "um requisição", "no tabela", "uma problema".

### Measured
- Forum text nobody revised: 2 false of 90, and 2 of 61. Scientific articles: 1 false of 80.
- A suggestion for slips of the fingers ("tranporte") failed in articles, 10 false of 21, and was left out.
- 7.9% slower.

### Known limits
- Half of the slips still go unseen: 18 of the 36 found by reading 60 new paragraphs.

## 0.93.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.93/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Fixed
- Fewer false warnings in scientific articles: speech of an interviewee followed by who said it, quotations of old books, "as" and "os" used as pronouns, "as diferenças entre eles serão ressaltadas", an acronym explained in two languages.
- "Devido as" before an infinitive clause is a suggestion now, not an automatic fix.

### Added
- A page with every set of texts the program was measured on, with licences and gaps (`docs/evaluation/CORPORA.md`).

### Measured
- Scientific articles, second reading: 33 of 238 warnings were false (13.9%); 0.92 had 43 of 249 on the same articles. **The 8% limit failed twice**, so no rate is promised.
- Text nobody revised (a forum): 4 of the 300 warnings that were read were false (1.3%).
- Same speed as 0.92.

## 0.92.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.92/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` points at agreement that gets lost after the noun: "as casas bonita", "ficaram feliz", "a reunião foi adiado", "ela ficou cansado", "os professor", "as duas chave", "isso e importante". All of them are suggestions.
- "Eu ja usei" gets the note about the missing accent next to a foreign word.

### Fixed
- Right warnings that 0.91 had silenced are back ("uma pasta especifica que guarda", "de 1 à 250").

### Measured
- Slips planted in new sentences: 1,583 of 2,000 pointed at, 555 before.
- New text from a forum: 145 of the 150 findings that were read are right.
- 4% slower.

### Known limits
- An adjective after a noun is found in 102 of 400 cases: when it may belong to another noun, nothing is said.

## 0.91.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.91/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Fixed
- `diagnose` gives fewer false warnings on whole published texts: "essa variável especifica a causa", "chegar aonde as pessoas estão", "e os agride quando", "foi preciso a ajuda", "vários media", "ao calhas". For "estavam dormido" it now offers "dormindo".
- In a long text, what somebody interviewed says ("dor nas perna") is no longer corrected.

### Measured
- Published texts nobody had opened: 6.1% of the warnings are false (21 of 344), under the limit of 8% for the first time. The three measures before gave 12.6%, 12.8% and 9.1%.
- No automatic correction was wrong. Same speed.

### Known limits
- The 95% interval goes from 4.0% to 9.2%. In scientific articles 10 of 97 warnings were wrong.
- About 30 right warnings in 25,000 no longer appear in forum texts ("uma pasta especifica que guarda"). They come back in 0.92.

## 0.90.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.90/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` points at slips of people who write as they speak: "referente a linha", "devido a falta", "cheguei a conclusão", "o código em baixo", "o exemplo a cima", "um projeto aonde uso", "o programa as vezes demora", "haviam erros", "se houverem mudanças", "existe outras pastas", "ao invez". All of them are suggestions.

### Fixed
- "Lá em baixo" is right in Portugal. The program no longer points at it in a text that shows it comes from there.

### Measured
- New text, from a forum and from Wikipedia articles: 298 of the 301 findings that were read are right. The three wrong ones were fixed.
- Slips of eight kinds searched for in the forum: 761 of 1,036 pointed at, 372 before. Same speed.
- No form fails `compare`, in 8,007.

### Known limits
- "Em baixo" gets no warning when nothing in the text shows that it is from Brazil: 103 of the 143 searched for.

## 0.89.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.89/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Fixed
- `diagnose` points at a missing accent beside a foreign word: "tenho varias divs", "um exemplo no jsfiddle, porem ele não abriu". A foreign neighbour used to silence it.
- "Eu nao posso", "eu ja fiz" and "eu tambem quero" are pointed at.
- A name that only looks like old spelling, such as "jsfiddle" or "delphi", no longer silences suggestions near it.

### Removed
- Wrong warnings on "Eu digito o endereço", "quando digito o valor" and "o meu so" (the operating system).

### Measured
- Forum text: 10,105 of 10,981 words without their accent are pointed at, 9,194 before. Same speed.
- New findings read, in forum text and in Wikipedia articles: 113 right of 116. The three wrong ones were fixed.
- Wikipedia articles: 22 more warnings in 68,623 paragraphs.

### Known limits
- 876 of the 10,981 still pass unseen, half of them in sentences with too few words that only Portuguese has, others beside quotation marks or code, or after a capitalised word ("Eu ja usei o z-index").

## 0.88.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.88/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` offers the accent that is missing in a word that also exists without it, when the word before settles it: "no inicio", "um diretório especifico", "não ha" (new type `accent_in_context`).
- New suggestions for "e esta funcionando", "o problema e que" (new type `e_is`), "todos os campos tem" and "se alguém poder" (new type `future_subjunctive`).

### Measured
- New text, from a Portuguese programming forum: 162 of the 164 findings that were read are right.
- Slips of seven kinds searched for in that text: 804 of 1,044 pointed at, 203 before. Same speed.
- No form fails `compare`, in 2,385.

### Changed
- "O problema e que" failed twice in 0.87. It is back only at the start of a clause, after a short list of nouns.

### Known limits
- Revised text was only read in pages the project already knew.
- A foreign name with a doubled letter, such as "puppeteer", still counts as old spelling and silences the new suggestions near it.

## 0.87.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.87/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` points at everyday slips that passed unseen: "tornou se" (new type `clitic_hyphen`), "não existe provas", "falta fontes", "ontem a tarde", "estou a disposição", "as bases foram feita", "o vilarejo esta em festa", "os outros tem", "Porque eu não posso entrar?", "envez", "proceço", "não esqueça-se". All of them are suggestions.

### Changed
- `compare` reads every form of the new rules before it is offered. When it would see another meaning, the warning comes without a form.

### Measured
- New text: 207 of the 211 findings that were read are right, in the types that stayed.
- Slips planted in published sentences: 861 of 1,379 pointed at, 754 before. Same speed.
- No form fails `compare` outside a quotation, in 3,259.

### Not adopted
- "Em 1991 eles foi", "o problema e que" and ", mais acabou cedo" failed the conference twice and are not here.

### Known limits
- 518 of the 1,379 planted slips still pass unseen. The worst: "e" for "é", the plural lost in the adjective, "seção" for "sessão".
- "Porque" in a question did not appear in the new text. It was read only in text the project already knew.

## 0.86.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.86/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- The official essay rules of every Enem, 1998 to 2026. The 18 editions that were missing (1998 to 2012, 2014, 2015, 2021) were read in the exam booklets, calls and ordinance published by Inep.
- `dated_by: year`, for an official document of which only the year is known.

### Changed
- `rubric --plain` is in Portuguese to the last line. The JSON is the same.
- The page says that its sentences are a summary: agents were quoting them as the words of the official document.
- The Skill answers a question about an exam with its rule, instead of writing another version of the text.

### Fixed
- The rules of an exam now end with its year. A text dated November 2027 used to get the rules of Enem 2026.

### Measured
- New questions about old exams, same agent: 14 of 16 right with the Skill, then 16 of 16 after a fix. Without it, and with web search allowed: 9 and 12 of 16.
- No JSON report of the 37 earlier sources changed.

### Known limits
- For 1998 to 2010 the documents that were read give instructions to the candidate, not a list of what gets a zero.
- The call for the regular exam of 2010 and the participant's booklet of 2021 were not found.

## 0.85.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.85/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- `compare` starts faster: 422 ms instead of 590 for a short text, because it no longer loads the grammar rules.
- Long texts: a book of 98,000 words is compared in 85 seconds (0.83 was stopped after 12 minutes, unfinished). A Greek letter, a "µ" or a "ı" in the text no longer slows the search for names.
- The grammar rules of `diagnose` are now one function for each family, instead of a single one with 286 paths.

### Fixed
- Files with 100,000 blank lines, or a "word" of 200,000 letters, used to keep several commands busy for more than 100 seconds.
- A number of more than 4,300 figures stopped `compare` with an error.

### Measured
- No report changed: 18,152 texts in `diagnose`, and 3,332 reports of `compare`, `plan` and `route`, byte by byte against 0.83.

## 0.84.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.84/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- Official essay rules, by exam and year: Unesp 2024 to 2026, UERJ and UFRGS 2025 to 2027, UFSC 2026 and 2027, UnB and UFMS 2027, the second phase of the bar exam (OAB, 46th to 48th), and the written exams of CPNU 2, of the Câmara dos Deputados police and of the Fundação Florestal.
- `standards list --plain`: which exams and years are registered, in a few lines.
- `rubric --plain`: what gets a zero, what costs points and what only a reader can judge, on one page.
- `weight` in each criterion of the `rubric` JSON: the official weight, when the document gives one.

### Fixed
- `rubric --event-year 2027` for Unicamp answered that no rule was registered. A document without a year of its own now names the years an official source uses it in (`event_years`).

### Measured
- Ten new questions, three times each, same agent: 30 of 30 right with the Skill, 14 of 30 without it and with web search, 6 of 30 with neither.
- The 0.81 table (8 against 17 of 18) compared with an agent that could not search the web, and did not say so. It does now.

### Known limits
- The questions are about registered documents. For any other exam or year the program says it has no rule.
- The rules are shown in English, as they were registered.

## 0.83.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.83/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- **More "review", fewer "fail".** When a sentence was reworded and a "não", a "talvez" or a "por isso" changed in it, `compare` shows both sentences and asks, instead of failing (`rewording: reader_decides`). If your pipeline stops only on exit code 1, make it stop on 2 as well.
- Still fails: the same sentence with a "não" more or less; a cause that became "apesar de"; a number, a date or a name that the source does not have.

### Fixed
- Dates of a news item: the full date in the summary when the source has it in the dateline and says only "na terça-feira"; "ontem (18)" in a piece of the 19th.
- "hoje" for "atualmente"; "uma centena", "uma década" for the amount.
- The same name in another form ("LDO" and "LDOs", one letter apart) is a question, not a failure.
- A label in bold at the start of an item ("**Prazo:**") was read as a new name; "o caso" as a condition; "a prova" as certainty.

### Measured
- Right summaries that fail: 133 of 773, instead of 273 in 0.80.
- The same agent, on 153 summaries with one error: 1 left instead of 3. In 60 right summaries it changes 178 sentences instead of 418.
- None of the 7,828 planted errors that 0.80 reports went silent.

### Known limits
- 17% of right summaries still fail: 115 of those 133 only for a number, a name or a quotation that is missing or written another way.
- Summaries and errors were written by a model, from news and science.

## 0.82.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.82/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `accusation_settled`: somebody the source gives as accused becomes "culpado", "condenado" or "bandido". It fails when the source convicts nobody and asks when it convicts somebody.
- `open_claims`, and a list on the `--plain` page of a requested cut: up to six sentences of the source that are a suspicion, an accusation or somebody's version, for the agent to check that the summary does not tell them as facts. It does not change the status.

### Fixed
- Six tests that went through a list of cases would have passed with the list empty (found by Assertiva).
- The `--plain` page put double quotation marks around a word traded for its opposite.

### Measured
- The same agent with and without the list, on 154 summaries with an accusation told as a fact: 4 left as facts instead of 12. In 60 right summaries it changes 229 sentences instead of 245.
- "acusado" → "culpado" or "condenado": seen in 82 of 92; no alert in 240 right summaries.
- The first conference **failed**: a rule on the words alone found 29 of 197, and is not in this version.

### Known limits
- The errors were written by a model on request.
- The program does not know who is guilty; it only sees that the text says more than the source.

## 0.81.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.81/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- Official rules read from the source document, each with its address, the day it was read and the `sha256` of the file: eleven Enem essay editions (2013, 2016–2020, 2022–2026), Encceja 2026, Fuvest 2027, the Unicamp guidelines, and the thesis manuals of UFMG, UFPR, UFRJ and UFV.
- `rubric --event-year 2019` and `standards resolve --event-year`: the year of the exam is enough. A year without a registered document stays without a rule.
- `standards changes <edition> <edition>`: what came in, went out or changed.
- `--own <folder>`: the manual of a course, read together with the registered ones; it takes the place of another only when the file says so.

### Changed
- A reason for zero says that it is of the whole essay.
- Commands load only what they use: a short `compare` starts in 321 ms instead of 464, `standards list` in 230 instead of 384.

### Measured
- Six new questions about exams and theses, three sessions each: 17 of 18 right answers with the Skill, 8 of 18 without it. Those sessions used a description that mentions exams.
- That description is **not** in this version: it failed the limit on hurried requests (83 of 96 against 87). The description of 0.80 stays, and with it a bare question about an exam reached the tool in 5 of 18 sessions.

### Known limits
- No grade is ever produced. Enem 1998–2012, 2014, 2015 and 2021, Vunesp, UERJ and civil service exams are not registered.

## 0.80.0rc1 — release candidate (2026-12-29; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.80/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- `compare --omission-allowed`: when only the count of "não", "pode" or "deve" does not close, the report **asks** instead of failing, with the sentence of each side (`rewording: "reader_decides"`, `counted`). A sentence equal to the one of the source but for the "não" still fails, and so does what another rule shows. Without a requested cut nothing changes.
- Exit code: part of what was 1 (fail) under a requested cut is now 2 (review).

### Measured
- The same agent with the old page and the new one, on 240 drafts nobody had used: it puts right 103 of 104 turned claims with either page, and changes 381 sentences instead of 804 in the 136 drafts that were already right.
- This was the second conference. The first one **failed**: 96 of 100 against 100, with a limit of 2 fewer.

### Known limits
- 273 of 773 right summaries still fail, for a name, a date or a number the source writes in another way.
- One model, without the tools of a real session.

## 0.79.0rc1 — release candidate (2026-12-28; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.79/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Measured
- False warnings of `diagnose` on whole published texts nobody had read for the project, twice: **56 of 437 (12.8%)**, then **32 of 350 (9.1%**, 95% interval 6.6% to 12.6%), 0.35 per 10,000 words. The limit is 8%: both readings **failed**.
- The drop does not come from the fixes: on the texts of the second reading, 0.78 is wrong in 33 of 351 (9.4%).
- One of the 9 automatic corrections of the second reading was wrong, inside a French quotation.

### Fixed
- A short piece of a French, English or Spanish paragraph goes with the paragraph: "difficile à maîtriser" is no longer changed.
- No more warnings on an expression the text repeats ("os medida"), units ("kg kg⁻¹"), "onda de de Broglie", "um/a candidato/a a dirigente", "que a distancia da mãe", "eu digito", "considerou-se como referência a rotina", "termo-chave", and preferences about how an interviewed person spoke.
- "As mídias socias" gets "sociais".

### Known limits
- The effect of the fixes made after the second reading was not measured on new text.
- `missing_accent` and `repeated_word` stay as notes: 6 wrong of 56 and 3 of 25.

## 0.78.0rc1 — release candidate (2026-12-28; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.78/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` points out the missing accent in a single sentence given alone ("Ele nao veio."), when it ends with a full stop, "!" or "?" and every other word is known Portuguese.
- It suggests "às" in "chego as 8h", "Seguem" in "Segue os links" and "Olá" in "Ola Maria", and points out "por ai".
- Nothing is corrected by itself. A missing accent is a note, as in 0.76: the message says the right form, and there is no fix to apply.

### Measured
- In new text, on the second reading: "as 8h" 3 wrong of 60, "por ai" and "e ai" 4 of 60, "segue os links" 0 of 1, short sentences 0 of 3.
- No new suggestion on 1,500 sentences in six other languages.
- Of 1,000 short sentences stripped of every accent, 528 get a warning (473 in 0.77).
- Of 165 offered forms, `compare` rejects none outside quotations.

### Tried and left out
- "Agente vai" (1 wrong of 5, then 1 of 3) and "Esta tudo certo" (1 of 6).

### Known limits
- A sentence with no final punctuation still gets no accent warning.

## 0.77.0rc1 — release candidate (2026-12-28; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.77/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` suggests "por que" in "não sei porque a loja fechou", "em que" in "a cidade que eu moro", "de que" in "os dados que dispomos", "mesmos" in "os mesmo critérios", "vir" in "pode vim", "que" in "a atriz, cuja foi premiada", "Seguem abaixo" in "Segue abaixo os nomes" and "há" in "terminou a muito tempo".
- These are suggestions only.

### Fixed
- `compare` no longer fails a text because "não sei porque" was corrected to "não sei por que". It read the question as a cause that had been removed.

### Measured
- In new text, on the second reading: "não sei porque" 6 wrong of 95, "a cidade que eu moro" 3 of 71, "cuja foi" 1 of 29 (5 of 23 on the first reading), "os mesmo critérios" 0 of 43.
- Of 1,112 offered forms, `compare` rejects none outside quotations.

### Known limits
- "Não sei porque é que" is the usual spelling in Portugal; the suggestion follows the Brazilian norm.

## 0.76.0rc1 — release candidate (2026-12-28; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.76/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Measured
- False warnings of `diagnose` on 1,079 whole published texts nobody had read for the project: **58 of 460, or 12.6%** (95% interval 9.9% to 16.0%), 0.53 per 10,000 words. The limit was 8%, so this criterion **failed**. The 8.4% of 0.71 was optimistic.
- No wrong automatic correction (2 made).
- On 870 more new texts, three types were read again: missing crase 0 wrong of 14, missing accent 9 of 60 (15%), doubled word 6 of 31 (19%).

### Changed
- `missing_accent` and `repeated_word` are notes now: they show the place, with severity `info`, and offer no form to apply. The message of the accent note still says how the word is written. Both were above the limit of 10%.

### Fixed
- No more warnings on the language code "[ja]", "com respeito a decisão", "nos DE das", "uns aos outros melhor", songs made of vowels, refrains, the steps of a method and the notice at the foot of each page.
- A long article that quotes "quasi" or "cousa" is no longer taken for an old text.

### Documentation
- The page of the rules now has a measure for every rule, or says that there is none.

### Known limits
- The effect of these fixes on the overall rate was not measured on new text.

## 0.75.0rc1 — release candidate (2026-12-28; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.75/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` suggests the plural in "sua mensagens" and "bastante pessoas", the subjunctive in "embora ele é", "os" in "as milhares de cartas" and "há" in "moro aqui a quatro anos".
- It knows 91 more misspelled words, such as "felismente", "intinerário" and "reinvindicar".
- These are suggestions only.

### Changed
- `compare` accepts the change from "embora ele é" to "embora ele seja".

### Measured
- In new text: "sua mensagens" 1 wrong of 101, "as milhares" 1 of 36, "bastante" 1 of 25, the subjunctive 3 of 63 on the second try (7 of 61 on the first), "a quatro anos" 1 of 14, misspelled words 0 of 58.
- Of 1,647 offered forms, `compare` rejects none outside quotations.

### Known limits
- Only 55 of 85 planted cases of "bastante pessoas" are seen.

## 0.74.0rc1 — release candidate (2026-12-28; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.74/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` suggests the missing accent before a singular noun: "quanto a história do bairro", "pertence a mesma turma", "fomos a praia".
- It suggests "a" for distances ("fica há 20 km da capital"), "tampouco" for "e tão pouco avisou", and "entregue" for "foi entregado".
- These are suggestions only.

### Measured
- In new text: the missing accent 4 wrong of 100, long participles 2 of 44, "tampouco" 1 of 17, distances 0 of 16.
- Of 4,655 offered forms, `compare` rejects 2, both inside quotations.

### Known limits
- Only 29 of 150 planted missing accents are seen. When the sentence does not say which thing it means, the accent may not belong there, so the program stays silent.

## 0.73.0rc1 — release candidate (2026-12-28; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.73/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `compare` asks whether the meaning turned when a word gives place to its opposite: "votou a favor da obra" and "votou contra a obra", "culpado" and "inocente", "mal recebida" and "bem recebida". It is a question (`review_required`, code `opposite_word`), not a failure.

### Fixed
- The message of one alert could change from one run to the next when the source had an English date inside an English passage. The same input now gives the same answer.

### Measured
- In 2,059 rewrites delivered by real sessions: 2 with a new, wrong question; none starts to fail.
- Of 1,609 words traded for their opposites on purpose, 1,434 are pointed at (89%); before, 493 (31%).

### Known limits
- Only the listed pairs are seen, and the planted trades use the same list. An opposite said in other words still passes.

## 0.72.0rc1 — release candidate (2026-12-28; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.72/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` suggests "em que" for "casos onde" and "época onde", "fui" for "foi eu que", "de que" for "as músicas que você gosta", and "meio" for "meia escura".
- It suggests "mal-educada", "mal-entendido" and "malsucedida" for the forms written apart.
- These are suggestions only. In informal text the first four are not counted as errors.

### Fixed
- `diagnose` no longer questions "prefiro um livro mais curto do que este", which compares two things.
- `compare` reads "mal sucedida" and "malsucedida" as the same word.

### Measured
- In new text: "casos onde" 5 wrong of 58, "que você gosta" 1 of 23, "mal educada" 1 of 48, "foi eu que" 0 of 26.
- Offering a form for "prefiro o chá do que o café" failed twice and was left out; the warning stays.
- Of 1,510 offered forms, `compare` rejects 57, all inside quotations.

### Known limits
- "Meia escura" was found only once in the texts read.

## 0.71.0rc1 — release candidate (2026-12-28; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.71/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- Three checks of `diagnose` are now notes: a plural without agreement ("os livro"), a singular next to a plural ("pelo atrasos") and a repeated sentence. They point at the place, offer no form and ask for no edit. They were wrong in 10 of 24, 2 of 14 and 6 of 8 findings on whole published texts.

### Fixed
- `diagnose` is silent on right sentences it used to question: "bunga bunga", "Atta sexdens sexdens", "do cosmos", "as micro e pequenas empresas", "a ponte as distancia", and an acronym whose two expansions differ by one word.
- It recognizes passages in Spanish, and English inside lists, and does not check Portuguese grammar there.

### Measured
- False warnings on whole published texts nobody had read for the project: 17% in the first reading (68 of 398), then 8.4% in new texts after the causes were fixed (35 of 418), or 0.30 per 10,000 words. **The limit was 8%, so this criterion failed**, and the project claims no rate.
- No wrong automatic correction in either reading.

### Known limits
- About one warning in twelve was false on published text. Drafts by students were not measured.

## 0.70.0rc1 — release candidate (2026-12-28; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.70/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` suggests the hyphen that is missing ("segunda feira", "recém nascido", "micro ondas") and the form without the hyphen that the spelling agreement of 2009 dropped ("auto-estima", "infra-estrutura", "dia-a-dia").
- `diagnose` suggests the place of the pronoun in formal writing: "não encontrei-o" (o encontrei), "a rua que tornou-se" (se tornou), "tornará-se" (se tornará), "Me parece" (Parece-me).
- `diagnose` points at the comma between the subject and its verb ("O dono da padaria, chegou cedo"), at verb forms such as "proporam" and "tive-se", at "eles quer" and at "ela mesmo".
- These are suggestions only; nothing changes by itself. In informal text the place of the pronoun, "eles quer" and "ela mesmo" are not counted as errors.

### Fixed
- Before it offers one of these forms, `diagnose` reads the sentence with the form in place. When `compare` would reject it, the warning comes without a form.
- `compare` reads "pode-se ver" and "se pode ver" as the same, "se deve à geada" as a cause and not a duty, and "meia noite", "sexta feira", "Semi-final" and "multi-milhões" like their right forms.

### Measured
- In new text: pronoun 0 wrong of 80, comma 0 of 46, old hyphen 1 of 80, words written apart 2 of 80, "eles quer" 1 of 11.
- Three rules were taken out after two tries: "a turma saíram", "mais melhor" and "vende-se ovos".
- Offered forms that `compare` rejects outside a quotation: none of 29,191 in new text. Five earlier measures had found from 1 in 450 to 1 in 7,400, and led to the check above.

### Known limits
- "Proporam", "ela mesmo" and "subiu para cima" were read in only three, five and five cases.

## 0.69.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.69/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` suggests the accent that is missing in common words: "a policia" (polícia), "voce" (você), "votacao" (votação).
- `diagnose` suggests the right spelling of words often written wrong: "excessão" (exceção), "atravez" (através). These are suggestions only; nothing changes by itself.
- Both rules speak only in running text in today's Portuguese. They are silent in titles, list items, quotations, old texts and beside words of another language.

### Measured
- 333 findings read in new text: 323 are right (2.5% wrong for accents, 3.8% for spelling; the limit is 5%). It is the third try; the first two were wrong 7% of the time and were never released.
- The forms suggested were applied one at a time, 3,162 in all. `compare` rejected four, all inside quotations.

### Known limits
- It is not a spell checker: it knows the words in its lists. It saw 106 of 150 accents removed on purpose, and 91 of 150 misspellings put in on purpose.

## 0.68.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.68/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

There is no 0.67: an attempt to point at missing accents was wrong more often than its limit, twice, and closed without a version.

### Added
- `diagnose` suggests the right word where another that looks like it was written: "bom censo" (senso), "risco eminente" (iminente), "infligiu a lei" (infringiu), "em cheque" (xeque), "a medida que", "haja visto", "nem se quer", "as vezes".
- `diagnose` suggests the right number in "devem haver", "falta dois parafusos", "dois pão", "eles próprio" and "já é duas horas", and "mim" in "veio para eu". They are suggestions only; nothing changes by itself.

### Fixed
- `compare` reads "haja vista que" as a cause, like "haja visto que", and "senão houver verba" as "se não houver verba".
- `compare` reads "seis ponto" and "seis pontos" as the same amount, and "AS vezes" as a shouted article, not an acronym.

### Measured
- 269 findings read in new text: 259 are right, and the worst kind has 8% wrong. In 39 of them 0.66 already gave a warning, 36 times without the right form; now there is one warning, with the form. It is the second try; in the first one three kinds missed the limit of 10%. The forms suggested were applied one at a time: in the last of six draws `compare` rejected 50 of 2,069, all inside quotations.
- A rule for the comma between the subject and its verb was wrong in 11% of the cases, twice, and was taken out.

### Known limits
- "Veio para eu" and "já é duas horas" were read in only two cases and one.

## 0.66.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.66/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` suggests the right form for slips that school books list: "se ele propor" (propuser), "tinha chego" (chegado), "é necessário a presença" (necessária), "tratam-se de" (trata-se), "cujo o" (cujo), "entre eu e você" (mim), "há dois anos atrás", "oque", "cidadões", "o artigo contêm", "das 8h as 18h", "à respeito", "saiu porque?", "aonde ele está", "assistir o jogo", "mandato de prisão" and "foram vendido". They are suggestions only; nothing changes by itself.
- In an informal text, "assistir o jogo", "há dois anos atrás", "é necessário a" and "foram vendido" are not listed as errors in the review plan: they are common in speech.

### Fixed
- `compare` no longer takes for a stated cause the "porque" that opens or closes a question.
- `compare` counts "devido àquela obra" as a cause, and reads the need in "oque preciso".
- `compare` reads the plural of a marker like its singular ("garantido" and "garantidos", "estão ligado a" and "estão ligados a").

### Measured
- 441 findings read in new text: 438 are right, and the worst of the 17 kinds has 8% wrong. It is the second try; in the first one two kinds missed the limit of 10%. The suggested forms were also put in place, one at a time, in articles nobody read: `compare` failed two of 3,186 outside quotations, the cause was fixed, and then none of 2,951 in other articles.
- Three kinds were taken out: "a aquela" had 14% wrong, and "está meia cansada" and "segue anexo as fotos" never turned up in the texts drawn.

### Known limits
- "O artigo contêm" is seen in 35 of 150 slips put in on purpose, and "das 8h as 18h" in 32 of 147.
- "Entre eu e você" and "tinha chego" were read in only seven and three cases.

## 0.65.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.65/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` suggests the right word where another that looks like it was written: "esta sendo" for "está", "pode esta" for "estar", ", mais ele não" for "mas", "não e verdade" for "é", "nada haver" for "a ver", "o livro trás uma" for "traz", and "derrepente", "concerteza", "apartir de", "afim de", "encima de", "interviu". They are suggestions only; nothing changes by itself.
- "Os documentos está" is suggested as "estão", and "os moradores da vila tem" as "têm", with a few words between the subject and the verb.

### Changed
- In a text with old spelling, "afim de" and "para traz" stay as they are.

### Fixed
- `compare` counts "ocasionados por", "gerados por" and "decorrentes de" as a cause; only the singular counted.
- `compare` no longer takes for a name the first word right after a list or reply mark ("*Concerteza", "::Derrepente").

### Measured
- 379 findings read in new text: 368 are right, and no kind has more than 7.5% wrong. Each form offered was also put in place in 17,663 new paragraphs: of 2,983, `compare` refused none outside a quotation. It is the second try; in the first one two kinds had 11% and 12% wrong. A ninth kind ("foram vendido") had 12.5% wrong and was taken out.

### Known limits
- "Os documentos está" is seen in 26 of 150 slips put in on purpose, and "os alunos tem" in 38 of 150.
- "Mais" for "mas" is not seen before a noun ("mais o dono não veio").

## 0.64.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.64/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` suggests a form for eight slips common in student writing: "ainda sim" for "ainda assim", "existe a séculos" for "há", "graças as doações" for "às", "os alunos tem" for "têm", "da empresas" (one word singular, the other plural), "destaca-se as obras" for "destacam-se", "foi realizado a contagem" for "realizada", "de das duas ruas" for "das". They are suggestions only; nothing changes by itself.

### Changed
- A suggestion inside a quotation says that the passage stays as quoted unless a person decides.
- `diagnose` takes 19% less time and `compare` 11% to 13% less, with the same reports.

### Fixed
- `compare` took the first word of a text that opens with a list mark ("* Aplica-se…") for a name.

### Measured
- 481 findings read in new text: 464 are right, and no kind has more than 7.5% wrong. It is the second try; in the first one two kinds had 13% wrong.

### Known limits
- "Os alunos tem" is seen only when the subject stands right before the verb: 30 of 150 slips put in on purpose.
- A Spanish passage can still get a wrong suggestion.

## 0.63.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.63/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- `compare` no longer fails a text for a value the source has in another form: "8 outubro de 2008" told as "8 de outubro de 2008", "1 175" as "1.175", "500,000" as "500.000". The words beside the value must match too. When the source has only the parts of a date, or a close number, it is a point to check.

### Measured
- 366 new texts, from articles no round had used: 50 failed and 41 fail now, and no text fails that did not before. Of 1,279 planted numbers, units and dates that nobody wrote, 1,277 still fail, and all are pointed at. The 49 values accepted without an alert were read one by one; none is wrong.

### Known limits
- "23,3/100.000" told as "23,3 por 100 mil" still fails.
- Some right texts still fail. What is left has many small causes; five ideas for them were measured and refused, because each lets too many real errors through or helps too little (`docs/releases/v0.63/PLAN.md`).

## 0.62.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.62/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `compare` asks about a person who stands where the source has another: "o ministro da Fazenda, Rui Prado", when the source gives that office to Ana Couto. It looks at the office, at the words around the name, and at two names of one sentence that changed places. It is a point to check, never a failure, and only for names the source shows to be of people.
- A new package for the blind human review, with 36 pairs instead of 18 (`docs/releases/v0.62/HUMAN_REVIEW.md`). Nobody has answered it yet.

### Measured
- 226 new texts, from articles no round had used: two people traded one for the other are pointed at in 95 of 155 planted cases instead of 38. The question appears in none of the texts with nothing planted, and no text changes its result.

### Known limits
- Four in ten of those trades still go unnoticed, and trades between places or between institutions are not covered.

## 0.61.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.61/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `compare` asks about a number of the source that stands in the place of another: "um rapaz de 2 anos", when the source says 21 and the 2 belongs to something else; and about a score the source does not have ("3 a 2" for "três a um"). It is a point to check, never a failure.

### Measured
- 1,432 summaries not used for this rule, with wrong numbers planted: one number of the source in the place of another is pointed at in 409 of 510 instead of 348; two numbers traded, in 1,276 of 1,439 instead of 1,192. The question appears in 9 texts with nothing planted, and in 1 of 760 comparisons without a requested cut.

### Not adopted
- There is no 0.60. The same question for names of people (two of them traded in a summary go unnoticed two times in three) was wrong in 4 of 188 new texts, over its limit of 1%, and left the program (`docs/releases/v0.60/AUDIT.md`).

## 0.59.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.59/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- When a cut was asked for, `compare` no longer asks about a word that left with its whole sentence ("cerca de", "quase", "pode"), about the shorter length, or about greetings and signatures. A "não" that is gone is still always asked. What fails does not change, nor do comparisons without a requested cut.
- The page lists the sentences left out in one line, with their own words.
- `compare` takes 17% less processor time; the reports are the same.

### Measured
- 514 new delivered texts: the page of the median text has 4 points instead of 6. Of 533 questions that went away, 100 were read beside the source: all about a passage the request had cut, or a greeting.
- 1,543 of 1,572 words taken out on purpose are still asked about, and all of 329 words and 499 claims put in.
- 100 real sessions: every reply that compared tells so, and none denies it.

## 0.58.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.58/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Fixed
- A sentence no longer ends at the point of an initial or of "et al.": "E. coli", "D. João", "O Estado de S. Paulo", "Moura et al. (2016)". After a label it still does: "vitamina C. A dose".
- `compare` asked whether words traded sides whenever a summary moved "no sábado" to the front. When the text was shortened, it now asks only about the words beside the verb, or beside "antes" and "depois".

### Measured
- 8,000 new paragraphs of Wikipedia: sentences ending in a lone letter fall from 7,068 to 1,459, with no new cut. Of 150 points read, one should have closed the sentence.
- 514 new delivered texts: the question about traded sides appears in 22 instead of 191. Of 100 questions that went away, read beside the source, none hid a trade. 49 of the 51 planted trades 0.57 saw are still seen. No text starts or stops failing.

## 0.57.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.57/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `diagnose` and `proofread` see four common slips of student writing: "devido as chuvas" (corrected to "às" outside informal register), "a dois anos atrás" ("há"), "os mesmo artigos" ("mesmos") and "existe muitos motivos" ("existem"). The last three are only suggested, and nothing inside a quotation changes.

### Measured
- 475 findings read, one by one, in paragraphs of Wikipedia no round had read for these rules: 1 of 110 automatic corrections is wrong, and 3 of 282 suggestions.
- `compare` fails none of the 595 corrected paragraphs. In 5,952 published texts there are 15 new findings, all right. No finding of 0.56 disappears.

### Not adopted
- A rule for "uma vez definida as rotas" was wrong in 9 of 71 findings, then in 12 of 83 after a fix. It left the program.

## 0.56.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.56/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- The Skill no longer ends a reply with "não comparei com o original pelo programa" after comparing. It says to compare before answering.
- `compare --shorten-request` reads dates, times, numbers, names and denials of the English and Spanish passages of a source in Portuguese. A translated value is a point to check, not a failure, and the page says the rest of the translation is up to the reader.
- The page says where a value stands in the source: inside a quotation, or in another language.

### Fixed
- The "1." of a summary in topics was an invented number.
- `compare --plain` stopped with an error when the text denied something in other words.
- In a PDF, a line with two fonts of the same size broke the paragraph, and "fi" came out with its bytes swapped.

### Measured
- The same 280 requests answered in real sessions with each version of the Skill, on texts not used before: a reply denies the comparison it ran in 0 of 274 instead of 26 of 268, and tells about it in 271 of 274 instead of 240 of 268.
- Summaries and messages of essays that quote another language: 68 of 385 fail instead of 112, and no text fails only now. Every text no longer failing was read beside its source.
- Of 4,221 planted alterations 0.55 points out, 3 pass; none of 1,089 names of places does. Comparisons without a requested cut are identical.
- The first conference failed three criteria. The rules were changed, and other texts decided.

## 0.55.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.55/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- `pdf extract` reads a PDF by the place of its letters, with the optional `pypdfium2`: running heads, page numbers and line numbers go to `set_aside`, tables to `protected` with a marker in the text, a paragraph cut by a page or a figure is whole again, and a word broken at the end of a line is joined. Without `pypdfium2` the old reading still works and the report says what it cannot see.
- A narrow column pasted from a PDF is no longer taken for verse, which switched the correction off.

### Added
- `diagnose` suggests the right form of "superior à 20 kg", "à essa oficina", "à serem trocadas", "de 1912 à 1916" and "compra-la", and asks about "à moradores". Nothing of this is corrected without the person.

### Fixed
- "A solda os une" was told to take an "s". `compare` read "à uma oficina" as an hour.

### Measured
- 60 articles not used before, with the web page of the same article as the answer: 3,005 of 3,184 paragraphs come out whole instead of 2,493, and 6 of 692 table rows sit in the text to correct instead of 596. No letter read is lost, and reading is faster.
- Correcting the crase and the accent automatically failed twice: 11 of 150 wrong, then 5 of 150 on other texts, against a limit of 2%. The automatic correction left the product. As suggestions, 222 of the 228 read are right.

## 0.54.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.54/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- `compare --shorten-request`: what the source says inside quotation marks explains a "não", a "deve" or a "pode" of the summary; a remark about the text itself ("o texto não informa o preço") is not a new denial; "não só" and "mais do que nunca" may leave without counting as a lost one. "Não só chegou" -> "não chegou" now fails.

### Added
- The project page and a short README in English, with new examples answered by the engine itself.
- An Amazonian vocabulary of 1931 in the atlas (82 records, Amazonas and Pará), the first dated evidence after 1928.
- `scripts/private_pilot.py`: measures private documents on the owner's machine, with the author's consent; only totals leave it.

### Measured
- 250 texts not used before, of four genres (news, science, essays, speeches), one summary and one message of each, written in real sessions: 75 of 493 shortened texts fail instead of 83, and no text fails only now. The eight texts no longer failing were read beside their sources.
- None of the 1,480 planted alterations and none of the 62 claims turned by another model that 0.53 points out stops being pointed out. Comparisons without a requested cut are identical, and `compare` is not slower.
- Requested summaries of essays fail far more often (23 of 79) than those of speeches (5 of 79); the causes have not been read yet.

## 0.53.0rc1 — release candidate (2026-12-27; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.53/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- `compare --shorten-request`: a name nothing in the source explains is now the failure itself. It used to be a point to check, while the list of failures showed what the summary had left out.
- A name the source explains no longer turns every requested cut into a failure: "STF" for "Supremo Tribunal Federal", the "INFORME" of a heading, the "[Nome]" of a signature. When such a name takes the place of another, the one that left is still a failure.

### Measured
- 190 news items not used before, one summary and one e-mail of each, written in real sessions: 59 of 370 shortened texts fail instead of 67, and no text fails only now. The eight texts no longer failing were read: no wrong name or number in them.
- When another model swaps a name, the failure says which name in 103 of 120 texts instead of 2.
- Two of the 107 swaps 0.52 pointed out in some way are now only points to check: both use words of the source itself ("Departamento do Tesouro" -> "Departamento de Estado"). That is exactly the limit set beforehand. The first attempt let 3 of 97 through, did not pass, and was made stricter.
- Comparisons without a requested cut are identical, and `compare` is not slower.

## 0.52.0rc1 — release candidate (2026-12-26; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.52/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `compare --shorten-request`: a text that denies what the source states ("será necessário" -> "não será necessário") or states what the source denies ("não podem ir" -> "podem ir") fails, with both sentences side by side. The markers used to be counted, and the "não" that left with the clauses cut hid the one that came in.
- 480 news items no round had read, collected for the conferences (`evals/v052/`, manifest only).

### Measured
- 160 news items not used before, one summary and one e-mail of each, written in real sessions. A claim turned into its contrary by another model fails in 82 of 95 texts instead of 68; a planted "não", in 393 of 425 instead of 330; a removed one, in 70 of 102 instead of 46.
- One faithful text of 243 fails only now: "não entendem tanto quanto imaginavam" -> "entendem menos do que imaginavam".
- No failure is lost, and comparisons without a requested cut are identical. `compare` takes 6% longer on shortened texts.

## 0.51.0rc1 — release candidate (2026-12-26; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.51/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- `compare --shorten-request`: a "não", a "pode", a "deve" or a cause that left with the clause the summary cut, or that came from another sentence of the source, is now a point to check and not a failure. One that is gone from what stayed ("não pode viajar" -> "pode viajar") still fails.

### Added
- An alert, with or without a requested cut, for 17 pairs of words that look alike and mean different things: "ratificar" and "retificar", "iminente" and "eminente", "de encontro a" and "ao encontro de". It asks to check, because the swap may be the right correction.

### Measured
- 160 news items not used before, one summary and one e-mail of each, written in real sessions: 44 of 232 shortened texts fail instead of 49. No text fails only now, and nothing changes in comparisons without a requested cut.
- Of 870 planted changes of meaning that 0.50 pointed out as failures, 3 no longer are. One is a real loss: "está ligado a" -> "não tem relação com".
- 10 altered texts that used to fail because of an unrelated false alarm are now only points to check.
- `compare` takes 11% longer on shortened texts.

## 0.50.0rc1 — release candidate (2026-12-26; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.50/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- The description of the Skill, which is what the agent reads to decide whether to use it, now names what people ask in a hurry (a sentence, bullet points, what it is about, help to understand, only the mistakes), says that a small or urgent request is also for it, and says what it is not for (looking up a fact, translating, converting a file). The engine and the commands do not change.

### Measured
- 16 hurried requests written before the change, 128 real sessions with each version, on news not used before: the Skill was used in 117 instead of 104. In 12 usual requests it was used in 48 of 48 sessions, as before; in 8 requests that are not for it, in 0 of 40.
- The delivered text did not get better in this conference: `compare` fails 13 of 64 texts with either version, 3 have a serious error of fact with either, and the median session takes 31 seconds instead of 30.
- It took two conferences. In the first one the total passed, but two of the 16 requests used the Skill in fewer than half of the sessions. In the second one the disk filled up, and 58 sessions were run again, chosen by time and not by result.
- Known: "Tira só os erros de digitação." still leaves the Skill out in half of the sessions.

## 0.49.0rc1 — release candidate (2026-12-26; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. There is no 0.48: its change failed the conference twice and left the code (`docs/releases/v0.48/AUDIT.md`). Queue in `docs/releases/v0.49/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `compare --plain`: the same alerts in everyday Portuguese. The first line is the result (IGUAL, REPROVADO, CONFERIR, SEM APONTAMENTO); then what to fix, what to read again, what was left out on request, and the sentence that ends the reply. A long sentence is cut where the two sides differ. The JSON and the exit codes do not change.

### Changed
- The Skill reads that page and answers the person without statuses, gates or alert codes. When a point is still open, it shows the passage to check and no longer says that nothing changed.
- The Skill also compares new texts (summaries, messages, plain-language versions), which it sometimes skipped because they are not "an edit".

### Measured
- 144 texts not used before, 20 new requests, one real session with each version of the Skill: replies with a status or an alert code went from 96 to 1; replies with any word of the tool, from 94% to 31%. Read blind twice, the new reply was preferred 52 times and the old one 21.
- The delivered text did not get worse beyond the limits set before: 1 text with a serious error of fact against 4, 30 deliveries that `compare` still fails against 25, 20 planted slips left against 18 (of 112).
- It took four conferences. The first of this round failed because two replies silenced a real change: the page showed only the beginning of a long sentence.
- Two common requests ("Resume, por favor. Tenho um minuto para ler." and "Revisão rápida aqui: só o que estiver errado.") often do not trigger the Skill (10 of 14 sessions), in both versions.

## 0.47.0rc1 — release candidate (2026-12-26; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. There is no 0.46: its change failed the conference twice and left the code (`docs/releases/v0.46/AUDIT.md`). Queue in `docs/releases/v0.47/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- `compare --shorten-request`: one new value no longer turns every cut into a failure. It keeps as failures only the cuts of its own kind (amounts or dates), the ones it may have replaced. A name with no trace in the source still does it for all of them.
- A value the source has only inside a quotation is a question with a true message, no longer "not in the source", when some word next to it came along.
- The same goes for a name in another form ("SP" for "São Paulo", "Chile" for "chileno", a doubled letter) and for a blank left between brackets ("[Cargo]").
- "1º de janeiro" and "1 de janeiro", "24/04" and "24 de abril" are the same date; "1ª" for "primeira" is a question. "Nesta segunda (6/10)" is read as a day of the week, and "14.308.215." at the end of a sentence as a number.

### Fixed
- "9 milhões" -> "10 milhões" passed as rounding under a requested cut. One figure has nothing to round.

### Measured
- 160 news texts not used before, one real session of the Skill on each: of the 159 shortened texts, `compare` failed 61 and now fails 42; the failures it lists went from 608 to 212.
- None of 627 planted changes (a number, a day, a name) went unnoticed, and no text fails only in the new version. Of 49 values and names that became questions, all say what the source says.
- The first attempt let two planted changes through and was run again, corrected, on 160 other texts.
- 42 texts still fail. Some have real errors, others get alerts of cause, negation or modality that the cut itself sets off.

## 0.45.0rc1 — release candidate (2026-12-26; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. There is no 0.44: its rule failed one criterion twice and left the code (`docs/releases/v0.44/AUDIT.md`). Queue in `docs/releases/v0.45/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- `compare` no longer takes three kinds of slip put right for a change of meaning: a small word written twice ("julho de de 2020"), a noun without the "s" its determiner asks for ("as causa") and two neighbouring letters swapped ("infomrou"). The pairs are listed in the report as `slip_mended` (info), and every other check runs as before.
- Quotations, protected terms, code, addresses and names keep raising an alert when their letters change. So do slips of other kinds: a letter missing, added or changed.

### Measured
- 760 science texts not used before, with planted slips, where the edit only fixes them: 47 got a false alert, now 8. With a change of meaning beside the slip, none of 670 went unnoticed.
- 1.9 million words of Wikipedia talk pages not read before: of 100 words the rule took for slips, 4 were not, and none of those silenced an alert.
- The first attempt had too few texts to prove the first criterion (137, not the 300 planned) and was run again with the same code.
- Ordinary comparisons take the same time.

## 0.43.0rc1 — release candidate (2026-12-26; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.43/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- The Skill runs each command alone and reads the `status` in the JSON. It used to ask for the exit code, so agents wrote compound commands that the host refuses or asks the person about.
- A text requested as short, brief or quick has at most three sentences, besides greeting and signature. A size given by the person wins.
- When the request is to correct, each change must fix something that breaks a rule. Matters of taste go in the reply, not in the file.
- The engine is the same as in 0.42.0rc1.

### Measured
- Sixty-four public texts not used before, one live session per version, one model and one host. Sessions with a refused command 0 (30 before); short texts 85 words on average (134 before), and the judge preferred the new ones 12 to 0, with 12 ties; texts with a real error 1 in each version.
- In 24 texts with 96 planted slips, both versions fixed 92. The four left are inside quoted speech, and the person is told.
- The first attempt failed one of the six criteria (it changed more places that were not wrong) and was changed. The second shows no loss there, not a gain: 33 places against 37.

### Known issue
- `compare` can report a critical failure when the edit only fixes a slip next to a date ("julho de de 2020"). It is the first item of the next round.

## 0.42.0rc1 — release candidate (2026-12-26; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.42/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- The Skill is now used when the request makes another text out of the given one: a summary, an e-mail telling a piece of news, an explanation in plain words. Its description did not name these requests clearly, and the agent often answered alone, without checking anything.
- For these requests every sentence needs a passage of the original behind it. Advice, opinions, promises and causal links that the original does not make are left out, and `compare` runs before delivery.
- The engine is the same as in 0.41.0rc1.

### Measured
- Ninety public texts not used before, one live session per version, request wordings not used before. In 72 e-mails, summaries and plain-language texts: Skill used in 72 (41 before), `compare` run in 59 (26 before), texts with a factual error 2 (14 before). A second model named the errors; the author of the change labelled them without seeing the version.
- In eight requests that are not for this Skill (code, translation, counting, English), it was not used, as before.
- The first attempt failed four of the six criteria and was changed.

### Known cost
- A summary takes 92 seconds instead of 23 on average. "Short" e-mails got longer (180 words, 158 before), and the judge liked the old e-mails more often (9 to 5), as well as the old corrections (4 to 0, six texts).

## 0.41.0rc1 — release candidate (2026-12-26; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.41/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- The Skill looks spellings up (`atlas orthography`) **before** it corrects an old text, and does not update the spelling unless the request says so. The step used to be far from what agents follow, and "revise" could be read as "modernise".
- `atlas orthography`: `period_spelling` comes first in the answer and has a third list, `unlisted`: words the counts do not have, most of them right ("cultivae"), some of them slips ("diffunddir"). The suspicions in `not_found` are the same as before.

### Fixed
- `atlas orthography`: when a text is not recognised as old and no year is given, the answer says that nothing was looked up. It used to leave the search out in silence.
- Live-session records: the hash of the Skill no longer includes the `__pycache__` that the session itself creates.

### Measured
- Twenty passages of old books not used before, two planted slips in each, one live session per version: looked up first in 20 of 20 (2 of 20 before); period spellings changed without being asked, none (4 before); slips repaired, 32 of 40 (31 before), which is no real gain.
- The first attempt failed one of the six criteria and was changed; the second passed them all, on new passages.
- Five texts of today and one request to update the spelling: same results as before.

## 0.40.0rc1 — release candidate (2026-12-26; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.40/EXECUTION_STATE.md`, plan and results in `PLAN.md` and `AUDIT.md`, the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Added
- `compare`: in a text with old spelling, a word and the same word in the spelling of today ("pharmacia", "hontem", "Brazil") are compared as one. The change is one question, `spelling_modernized` (`major`), with the pairs. It used to fail as a lost value or an invented name, or, when only accents changed ("ha remedio"), to say nothing. Quotations, protected terms, code and addresses keep their letters.
- `atlas orthography`: for an old text, `period_spelling` lists the spellings that books of the time have ("abrio", "seos") and the words that look like typing slips, with the near word ("coronnel": "coronel"). It only lists. **Adopted by the maintainer's decision:** it missed one criterion, accusing 1.4% of the spellings read (10 of 712) over a limit of 1%.
- The Skill says what to do with that question and when to run that command.

### Changed
- `diagnose`: the plural-agreement warning ("os livro") is no longer given before a verb ("a guia os abriga"), a foreign plural or "aos poucos". **Adopted by the maintainer's decision:** in v0.38 it missed one criterion by one warning. It is still only a suggestion.

### Fixed
- `compare`: a name with "sh" in another spelling ("Shiva", "Siva") is a question again. A second function of the same name had hidden the first since v0.14.

### Measured
- Old spelling, 120 passages of documents not used before, words read and labelled first: of 54 where only the spelling changed and `compare` raised false alerts, 48 now get only the question. 924 of 1,015 updates are in it, and none of the 931 pairs it cites is another word. Planted errors still named: 173 of 174.
- Text of today: 760 stored rewrites give identical reports. Offline campaign: 4,691 rows of ten sets already read, none lost.
- Plural warning (v0.38): 149 of 170 false ones gone, 7 of 221 right ones lost.
- Typing slips in old text: 72% of planted ones found, with about 3 suspicions per thousand words. An empty list does not mean a clean text: words of up to three letters are not checked, and "uvvas" is missed.
- Twelve live sessions on old texts: a tie, with and without the Skill. Two more after the slip search was adopted: right texts, but the Skill did not run the command in either.

## 0.39.0rc1 — release candidate (2026-12-25; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. There is no 0.38: its change failed the conference. This round is a consolidation, not one rule: queue in `docs/releases/v0.39/EXECUTION_STATE.md`, results in `AUDIT.md`, the cumulative promise matrix, now with fidelity mode by mode, in `PROMISE_MATRIX.md`. Every plan was frozen before its code, and every label before any count.

### Added
- `compare`: a quotation that opens in one paragraph and closes in another. When its words are not in the other text in the same order, `maybe_quotation_changed` asks and points to where the change starts; `maybe_quotation_unmarked` when only the marks are gone. Both are `major`: a question, never a failure.
- `compare`: values that have only a few options (months, seasons, compass points, sides, ordinals, rates by time, "pode-se"/"deve-se"). A swap used to pass in silence.
- `compare` and `judge-prompt`: `--shorten-request "<the user's words>"`. What a requested cut leaves out becomes a question and is listed in `requested_omission`; a changed value still fails, and nothing is approved by it.
- `diagnose`: "disse que que há" is named as a doubled word, only suggested. The spoken "o que que é" is left alone.

### Fixed
- "Em 2019, mil pessoas": the thousand after a year and a comma was not read, so changing it to "milhões" passed in silence.
- "80 km/h" and "80 quilômetros por hora" are the same value; joining the paragraphs of a quotation no longer fails (111 of 167 to 6 of 167).
- A date cut by the end of a line no longer stops `compare`.
- A usage error no longer repeats what was typed, which could be a key.
- `atlas suggest`: a name that is not a referent is said to be so, and a form points to its referent.

### Measured
- Quotations across paragraphs, 200 passages read first: a removed word named in 153 of 153, none before; no question in 863 prose changes of the set drawn at random.
- Closed values, second conference: 96.7% to 100% of the swaps named, class by class; one new alert in 341 equal spellings.
- "Que que": 50 of 51 new warnings right, 50 of 55 slips named.
- Beside LanguageTool, on planted slips of the six kinds VozNativa covers: 85% against 92%; on published text, 0.07 against 22.97 alerts per thousand words. LanguageTool is not adopted.
- Twenty live sessions: the Skill triggered in 8 of 10 text requests and in 0 of 2 others. It kept a speech that the model alone corrected, and did worse on a summary and an old letter.
- Offline campaign: 4,691 rows of ten sets already read, none lost.

### Not included
- A change that let `compare` accept more faithful rewrites failed twice (47 to 29 and 65 to 44 refused; the plan asked for half). About one rewrite in three of a small model is still refused, most of them faithful.
- No usable source was found for regional vocabulary from 1929 to 1993, for the Federal District or for conversation; `SOURCES.md` says why, one by one.

## 0.37.0rc1 — release candidate (2026-12-25; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.37/EXECUTION_STATE.md`; plans frozen before each measure in `PLAN.md`, `PLAN_2.md` and `PLAN_3.md`; results in `AUDIT.md`; the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- `diagnose`: "narration switches from preterite to present" is named only when the sentence tells an event of the same past scene ("Davi vendeu o hotel. Em 1946 Davi se casa com uma pianista."). It is no longer named for a description ("O município foi criado em 1990. Faz limite com três cidades.") nor for a word that is not a verb in the present ("durante", "não"). It was, and still is, only a suggestion.

### Measured
- Two conferences on Wikipedia articles and talk pages, every warning read and labelled before any result was counted. The first failed: 6 of 13 right warnings kept, under the 60% asked. The second, on pages nobody had opened for this warning, met every criterion: 296 of 296 false ones gone; 11 of 16 right ones kept; 51 of the 60 kept that were read are right. No new warning, and nothing else changes in the diagnosis.
- The second reading was only partly blind: near the end of the list, its order gave away which warnings the new rule keeps. In the mixed part, 13 of 17 kept are right.
- Ten sets already read: no error type changed; offline campaign 4,691 rows, none lost.

### Not included
- A switch with no mark of time and no repeated subject ("Ana abriu a porta. O vento entra forte.") is no longer named.

## 0.36.0rc1 — release candidate (2026-12-25; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.36/EXECUTION_STATE.md`; plans frozen before each measure in `PLAN.md` and `PLAN_2.md`; results in `AUDIT.md`; the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- `diagnose`: "para mim" before an infinitive is named only where it may stand for "para eu" ("mandou o contrato para mim assinar"). It is no longer named in an opinion ("para mim apagar isso é um absurdo"), after a judgement ("é difícil para mim aceitar") or before a word that is not a verb ("envie para mim por e-mail"). It was, and still is, only a suggestion.

### Measured
- Two conferences on Wikipedia articles and talk pages, every warning read and labelled before any result was counted. The first failed: 20 of 22 false warnings gone in articles, under the 95% asked. The second, on pages nobody had opened for this warning, met every criterion: false ones gone 79 of 81 in articles and 94 of 95 in talk; 52 of the 55 kept that were read are right. No new warning, and nothing else changes in the diagnosis.
- Right warnings lost: 14 of 66. The plan asked to keep at least 50%, less than the 80% of v0.34; the result, 78.8%, would not have met the older limit.
- Ten sets already read: no error type changed; offline campaign 4,691 rows, none lost.

### Not included
- The slip that opens a clause ("para mim fazer isso, preciso de ajuda") is no longer named: it looks the same as an opinion.

## 0.35.0rc1 — release candidate (2026-12-25; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. There is no 0.34: its change failed the conference. Queue in `docs/releases/v0.35/EXECUTION_STATE.md`; plans frozen before each measure in `PLAN.md` and `PLAN_2.md`; results in `AUDIT.md`; the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Changed
- A doubled word ("o o cliente") is suggested and never fixed automatically. In published pages a third of those fixes spoiled the text ("o dobro da da Rússia"), and three rules failed to tell them apart. In `diagnose` it goes from `formal_error` with `auto_fix` to `possible_contextual_error` with `suggest`.
- `rewrite --mode PROOFREAD` names the doubled words it left in `left_to_a_person`, in the reason and, with `--text-only`, on stderr. No other automatic fix touches one of them.
- `diagnose`: "Tem" for "há" is named only with a clear sign ("Tem gente que…", "Tem alguém aí?"), no longer in "Tem três filhos."

### Added
- The project page builds its data from the code and the README and publishes itself on every push to main that changes what it shows. A test fails a version whose README, Skill, changelog, roadmap or document index is behind.

### Measured
- "Tem" for "há", 230 warnings read before any result was counted: false ones gone 147 of 148 in articles and 18 of 18 in talk; 30 of the 38 kept that were read are right. Right ones lost: 27 of 37, a cost the maintainer accepted.
- Doubled word, two conferences. The first failed: in 1 of 46,435 paragraphs the crase fix changed half of a doubled word. The second, on 5,099 new paragraphs, met every criterion: 2,082 automatic deletions become none and nothing else changes. No paragraph there had the defect of the first; that it is gone is shown by the paragraph that failed and by tests.
- Ten sets already read: no error type changed; offline campaign 4,691 rows, none lost.

### Not included
- "Para mim" before an infinitive is still named as before.

## 0.33.0rc1 — release candidate (2026-12-25; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. There is no 0.30, 0.31 or 0.32: their changes failed the conference. Queue in `docs/releases/v0.33/EXECUTION_STATE.md`; plan frozen before the correction in `PLAN.md`; results in `AUDIT.md`; the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Fixed
- `diagnose` and PROOFREAD: with a formal register declared, a plural "fazer" or "haver" that is right is no longer put in the singular ("os deputados fizeram um minuto de silêncio", "alunos que hajam concluído o curso"). A slip ("fazem dois anos que saiu", "houveram atrasos") still is.

### Changed
- Next to spelling older than the reforms ("elle", "annos", "quaes"), "haver" is suggested and never fixed automatically: there it often means to get or to have.
- "Fazer" with a length of time and no sign of who did it is a suggestion that explains the difference.

### Measured
- One conference, every automatic fix read before the new code was run; every criterion met, each source by itself. Current text (Wikipedia, 250 fixes): right plurals spared 12 of 12, slips still fixed 233 of 238. Old text (642 books of Project Gutenberg, 104 fixes): right plurals spared 66 of 67, slips still named 32 of 37, close to the 85% limit. No new fix and no new notice in 605 cases.
- Ten sets already read: no error type changed; offline campaign 4,691 rows, none lost.

### Not included
- Old text in an edition with modern spelling gives no sign, and "haver" is still fixed there.
- A doubled word that belongs to the text is still removed (v0.30 and v0.31 failed their conferences).

## 0.29.0rc1 — release candidate (2026-12-25; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. There is no 0.28: its change failed the conference. Queue in `docs/releases/v0.29/EXECUTION_STATE.md`; plan frozen before the correction in `PLAN.md`; results in `AUDIT.md`; the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Fixed
- `diagnose` and PROOFREAD: inside a passage that may be a quotation that runs over paragraphs, a formal error is suggested and no longer fixed automatically. Before, PROOFREAD corrected the quoted speech as if it were the author's prose.

### Changed
- After a quotation mark somebody forgot to close, errors are also only suggested, up to the next closing mark. The two cases read the same.

### Measured
- One conference, 320 texts never read before, frozen code against new; every criterion met. With a word doubled in a quotation that runs over paragraphs, PROOFREAD altered 138 -> 0 of 178. Fixes lost in prose: 18 of 2,364 (0.76%), 13 of them inside quoted speech. No other quotation is altered (0 of 255). `compare` gives the same results; offline campaign 1,393 rows, none lost.
- In the two sets chosen for having the problem, the fixes lost in prose are 2.3% and 3.0%; in the random set, 0.2%.

### Not included
- `compare` does not protect these quotations. Two rules failed their conference in v0.28.

## 0.27.0rc1 — release candidate (2026-12-24; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.27/EXECUTION_STATE.md`; plan and its two amendments in `PLAN.md`, `PLAN_2.md` and `PLAN_3.md`; results in `AUDIT.md`; the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Fixed
- A quotation opened by one kind of mark and closed by another (“assim") is a protected value. Before, PROOFREAD corrected it, `compare` rarely reported a change inside it, and the marks left over could protect the prose between two speeches instead.
- Straight marks inside straight marks: the outer quotation is protected, not only pieces of it.

### Added
- Project page on GitHub Pages, with examples computed by the checker itself, and a rewritten README.

### Measured
- Third attempt; the first conference rejected the rule and the maintainer authorized another, on new sets. The shipped code in 315 texts never read before, frozen code against new, in quotations with mixed marks: protected 0 -> 90 of 90; word deleted reported 17 -> 87 of 87; altered by PROOFREAD when a word is doubled 65 -> 0 of 87; false quotation issue when only the prose after it changed 11 -> 0 of 43. Straight inside straight: protected 0 -> 17 of 17.
- No genuine ordinary quotation loses a report. Offline campaign 1,842 of 1,842, no row lost.

### Not included
- Quotations that run over paragraphs. The rule failed its conference (one of three forgotten marks was joined to the next speech) and was taken out.

## 0.26.0rc1 — release candidate (2026-12-24; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.26/EXECUTION_STATE.md`; plan frozen before the correction in `PLAN.md`; results in `AUDIT.md`; the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Fixed
- `compare`: a quotation of any length is a protected value. Above 300 characters, a word deleted or replaced, an accent or a comma dropped, and the quotation marks taken out usually raised no issue at all. With straight marks, the unread quotation also shifted the pairs, so prose was protected in place of the next quotations.
- `compare`: when the source quotes the same sentence in two written forms, both are accepted. Any edit elsewhere raised a false `quote_form_changed`.

### Changed
- Numbers, dates and names inside a long quotation are protected by the whole quotation, as in short ones, and no longer one by one.

### Measured
- One conference per set, 300 texts never read before, frozen code against new; every criterion met. One change at a time in a quotation longer than 300 characters, reported as a change of the quotation: word deleted 6 -> 83 of 83; word replaced 1 -> 83 of 83; accent dropped 0 -> 83 of 83; comma dropped 1 -> 83 of 83; number changed 0 -> 31 of 31; quotation marks removed 0 -> 83 of 83.
- No type falls in short quotations. No quotation issue when nothing inside one changed. Offline campaign 1,540 of 1,541, no row lost.

## 0.25.0rc1 — release candidate (2026-12-24; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.25/EXECUTION_STATE.md`; plan frozen before the measures in `PLAN.md`; results in `AUDIT.md`; the cumulative promise matrix in `PROMISE_MATRIX.md`.

### Fixed
- `diagnose` and PROOFREAD: a quotation (quotation marks of any kind, or a `>` block) is no longer corrected, in any language. The slip is named as a suggestion with its fix. Before, the auto-fix changed it against `compare` itself, or the gate refused the result and every other fix of the text was lost. A text that is all between quotation marks is still the text to review.
- `diagnose`: a sentence or a quotation in French or English skips Portuguese grammar and the repeated word check ("J'ai tendance à regarder" loses no accent, "nous nous aimons" no word).
- `language_of`: "do" is no longer counted as English. A short Portuguese text with many "do" skipped the grammar.

### Changed
- A real slip inside a Portuguese quotation is no longer fixed automatically.

### Measured
- One conference, 314 texts never read before, frozen code against new; no criterion failed. With a slip placed in the quotation: quotations changed 25 -> 0 of 124; due fixes outside them delivered 15 -> 106 of 106. Published signals identical; offline campaign 1,411 of 1,411.
- Foreign passages marked by Wikipedia editors, with a slip placed in them: changed 42 -> 40 of 56. The rule reads whole sentences and quotations, and most of these are inside a Portuguese sentence without quotation marks. No Portuguese sentence was taken for a foreign one.

## 0.24.0rc1 — release candidate (2026-12-24; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.24/EXECUTION_STATE.md`; plans committed before the measures they govern in `PLAN.md`, `PLAN_2.md` and `PLAN_3.md`; results in `AUDIT.md`; one cumulative promise matrix in `PROMISE_MATRIX.md`.

### Fixed
- `diagnose`, crase: the auto-fix no longer removes a correct accent before a noun or an adjective in -ar, -er or -ir ("relacionadas à escolar", "em relação à líder", "à super-representação"), and it now sees the wrong one before a verb with a feminine object ("à tomar vacina").
- `compare`: a run of sentences removed at the start or the end of a text is reported as such, whatever its length.
- `compare`, `ledger` and the gates: a hexadecimal literal that mixes digits and letters ("0x1F") is protected.
- `compare`: "começa a partir de" is a lower bound, not the start of an event, and "começou à falar" is read as "começou a falar". Correcting the accent no longer raises major alerts.
- `redact`: recorded messages and command lines no longer keep JWTs, private key blocks, environment and JSON secrets, credentials in addresses, headers and cookies, or the tokens of GitLab, npm, PyPI, Hugging Face, Stripe and Google. A user's sentence is removed when four words in a row match, whatever the case, spacing or quotation marks; a path that is the home folder itself no longer leaves the person's name. The privacy gate reads the new provider formats too.
- Atlas: whether a record is historical no longer depends on today's date. Evidence that ends before 1950 is read only for a period that is as old or that covers it.

### Added
- Atlas: 97 dated regional records from three public domain works (Costa Rubim 1853, Romaguera Corrêa 1898, Callage 1928). Presence only, never an option to insert. 48 corpus sources.
- `scripts/human_review_package.py`: the blind review and the holdout request as two self-contained pages, and the summary of the files people send back.
- `docs/releases/v0.24/PROMISE_MATRIX.md`: one row per original id, checked by a test.
- Observatory: the dated vocabularies have a table of their own, apart from present use, and the 1.0 gates are read from the new matrix. The referent selector no longer overflows at tablet width.

### Measured
- Second conference, 240 texts and 11 targeted paragraphs never read before, all six criteria passed: correct accents removed 6 -> 1 (a French quotation, unchanged from before); false alarms 11 -> 6; the same 10 real slips; injected accents seen 186 -> 203 of 206; offline campaign 1,245 of 1,245.
- First sentence removed, unread text: named in 1 of 117 cases before, 117 after. Corrected accents in 516 published sentences: major alerts 373 -> 21.
- Sixteen live sessions, all with the right delivery; with and without the Skill tie on six easy tasks. The Skill triggered on 2 of 4 text requests; a wider description fixed that and triggered on a request that is not ours, so it was not adopted.
- The writer's condensation block stays out (`NOT_ADOPTED`) after two measured attempts.

## 0.23.0rc1 — release candidate (2026-12-23; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.23/EXECUTION_STATE.md`; plan frozen before the measures in `docs/releases/v0.23/PLAN.md`; results in `docs/releases/v0.23/AUDIT.md`; promise matrix delta in `docs/releases/v0.23/PROMISE_MATRIX.md`.

### Fixed
- `diagnose`, repetition: a scientific name whose genus and species are the same word is no longer cut by the auto-fix. In a bracket inside a sentence ("(Coturnix coturnix)") it is not flagged; at the start of a sentence a repeated content word is only a suggestion. A doubled function word ("Mas mas") is still fixed.
- `compare`, `ledger` and the gates: numbers glued by "x" (a score "1x0", a work schedule "6x1", a size "10x15 cm") are protected. A changed or swapped side is caught, and "1x0", "1 x 0" and "por 1 a 0" are the same; before, a change passed and only adding the spaces failed.
- `diagnose`, plural agreement: "os"/"as" right after "Deus", "Senhor", "Senhora", "Jesus" or "Cristo", before a word in -e or -a, is the clitic ("Deus os abençoe").

### Added
- `scripts/v023_build_conference_corpora.py`: a tenth conference set chosen by rule before any text is read (120 Wikinotícias pages, 120 SciELO articles of 2015), with two strata where the cases are likely (60 football pages; 3 articles with a repeated scientific name, of 20 sought). Manifests in `evals/v023/`.
- `scripts/experiments/v023_conference.py`: the v0.22 measures plus two direct ones, repeated names cut and glued numbers changed.

### Measured
- Development, 23 corpora: injected slips, genres and planner identical; only the four targeted false alarms go; changes of glued numbers caught 7 -> 38 of 38; offline campaign loses no row and gains one.
- One conference on the tenth set, frozen code against new: no criterion fails, and each of the three rules was confirmed on unread text, in small samples. In 303 texts, published signals go from 15 to 13 (the same 11 real slips; false alarms 4 -> 2); changes of glued numbers caught 4 -> 13 of 13; repeated names cut 1 -> 0 of 3; genres, planner and offline campaign identical. Recorded, not fixed: the auto-fix removes a correct crase before an adjective whose noun is understood ("relacionadas à escolar"), as it already did in 0.22.

## 0.22.0rc1 — release candidate (2026-12-23; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.22/EXECUTION_STATE.md`; plans committed before the measures they govern in `docs/releases/v0.22/PLAN.md` and `PLAN_CONSOLIDATION.md`; results in `docs/releases/v0.22/AUDIT.md`; promise matrix delta in `docs/releases/v0.22/PROMISE_MATRIX.md`.

### Fixed
- `diagnose`, crase: after "à", a word in -ar/-er/-ir followed by a feminine noun is an adjective ("à regular participação"), and a capitalized one inside a sentence is a name ("à Guiomar"). The auto-fix no longer removes a correct crase there. "à partir" and "à" before an infinitive are still errors.
- `diagnose`, plural agreement: "os"/"as" after "e", "mas" or "ou", before a word in -a or -e that a preposition of place or goal follows, is the clitic ("e os coloca na condição").
- `compare`, `ledger` and the gates: a clock time or duration written with minutes ("14h30min", "20h10m", "2min10s") is protected; before, a rewrite could change it unnoticed.
- `redact.strip_paths` (PR #24, merged on `main` during the round): folder names with an apostrophe (`D'Ávila`) no longer leak from recorded runs and error messages. In error messages, paths are now removed before quoted material is masked, because that apostrophe was taken for a closing quote.
- `redact.strip_paths` (PR #25, idem): also a name with an apostrophe next to a separator (`Santos'`) and, in a path that starts with backslashes, a name with spaces followed by `/`. "e/ou" after a path is kept.

### Added
- Atlas: 109 regional records of 1889 from 19 states (Beaurepaire-Rohan, public domain), each with the same province mark in two independent scans. They answer only when the requested period is equally old (`--period 1889`); `regional check` then shows `recorded_here` and the sense of the time. They carry no share, and `suggest` offers nothing new. `coverage` counts them apart, as `historical`.
- Genre catalogue: `discurso-de-plenario`, a floor speech with several addressees in one text.
- Corpus registry: CHLP-HistLing (unavailable), LHisPB, Beaurepaire-Rohan 1889 and the speeches of the Chamber of Deputies; the terms of PHPB, PHPB Hub and Tycho Brahe read and recorded. 45 sources.
- `scripts/v022_build_conference_corpora.py` (ninth conference set: 120 Wikinotícias pages, 120 SciELO articles of 2016), `scripts/v022_build_speech_corpora.py` (100 floor speeches of 2024 and 100 of 2023), `scripts/v022_community_counts.py` and `scripts/experiments/v022_conference.py`. Manifests in `evals/v022/`; no corpus text in the repository.

### Measured
- Development, nineteen corpora: injected slips identical by type; ten false alarms go and no new signal appears; offline campaign without plan or metamorphic change.
- One conference on the ninth set, frozen code against new: no criterion fails; injected slips, published signals (4 real, 2 false alarms), genres, planner and offline campaign identical. The set has no case of either rule, so both were confirmed in development only. Recorded, not fixed: a species name after a parenthesis ("(Coturnix coturnix)") is taken for a repeated word, with an auto-fix; a changed score ("1x0") goes unnoticed.
- Transcribed floor speeches: 3 signals in 100 texts of 2024 (1 real) and 4 in 100 texts of 2023 (2 real), all suggestions. The clock-time fix came after both sets had been read and is recorded as not conferred on new speech.
- Not done: spontaneous conversation, digital communities and regional evidence between 1889 and 1994 (no licensed source); human review and an independent holdout.

## 0.21.0rc1 — release candidate (2026-12-23; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.21/EXECUTION_STATE.md`; plan frozen before the measures in `docs/releases/v0.21/PLAN.md`; results in `docs/releases/v0.21/AUDIT.md`.

### Fixed
- `diagnose`, plural agreement: "os"/"as" before a verb with an unaccented derivational suffix of -ificar or -izar (-ifica, -iza), not after a preposition, is the clitic ("a superação das dificuldades as qualifica"); other endings in -a ("as técnica") and accented adjectives ("as específica") are still errors.
- `redact.strip_paths` (PR #21, #23, merged on `main` during the round): folder names no longer leak from recorded runs and error messages when a folder starts with a digit, an accented capital or a symbol (`2026-cliente`, `Área`); names with spaces (`Ana Maria`) are removed when a separator follows, and in running text this can also remove words between a path and a later slash.

### Added
- Upstream maintenance policy (PR #20, merged on `main` during the round): `references/MANUTENCAO_UPSTREAM.md`, linked from `SKILL.md`, says how a defect found during real use is reproduced, routed, fixed and integrated. It grants no authority by itself. Documentation only.
- `scripts/v021_build_conference_corpora.py`: an eighth conference set chosen by rule before any text is read (120 Wikinotícias pages after the 840 already used, 120 SciELO articles of 2017). Manifests in `evals/v021/`.
- `scripts/experiments/v021_conference.py`: the v0.20 measures, with the historical stratum as development.

### Measured
- Development, sixteen corpora and the historical stratum: injected slips identical by type; only the targeted false alarm goes, with the planner edit it caused; offline campaign identical.
- One conference on the eighth set, frozen code against new: all six criteria pass; injected slips, published signals (5 real, 3 false alarms), genres, planner and offline campaign identical. The rule was confirmed in development only (the set has no case). New patterns recorded, not fixed: a crase before an adjective in -ar read as an infinitive, with an auto-fix ("à regular participação"); a clitic after "e" before a verb in -a ("e os coloca").

## 0.20.0rc1 — release candidate (2026-12-22; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. This round groups the consolidation mandate (atlas and periods, genres, a historical corpus stratum, a live test of the Skill, diagnosis) instead of one version per grammatical case. Queue in `docs/releases/v0.20/EXECUTION_STATE.md`; plan frozen before the measures in `docs/releases/v0.20/PLAN.md`; results in `docs/releases/v0.20/AUDIT.md`; promise matrix delta in `docs/releases/v0.20/PROMISE_MATRIX.md`.

### Fixed
- `atlas.in_text` and `regional check`: the period counts (`--period`; evidence outside it abstains). `--period atual` (also "hoje", "contemporâneo", "current") is the last 25 years and says when the evidence is older than 10 years; a bare year stays a year. Each item says `sense_checked: false`, lists `other_senses` and, without a period, `evidence_period`. A capital or "Porto Alegre, RS" reaches the evidence packs through its state. A `summary` separates the packs' status from the atlas's (a live agent read the packs' "abstain" as the whole answer).
- Router: an explicit catalogue genre in the person's words ("é um romance", "artigo científico") keeps its family (`router_genre`) in diagnosis, planner and engine; the default register still comes from the value given.
- `diagnose`, plural agreement: a pronoun before a masculine participle after "ter"/"haver" ("tendo alguns assinalado"); after "todos"/"todas", an "os"/"as" of the other gender is the clitic ("todos as observem"); a prefix written apart before a plural ("seus pseudo Irmãos"); "amici" and "bastante" in the closed classes.
- `diagnose`, existential "haver": "se houveram" is the pronominal verb (behave).
- `diagnose`, repetition: a word before a hyphenated compound that starts with it is not a repetition ("e e-mails"; the auto-fix deleted the conjunction).
- PT-PT markers: "partilha" after an article is the noun, standard in PT-BR.

### Added
- Atlas: ALiB QSL 85 ("libélula", Aguilera & Silva, *Alfa* 2021, CC BY 4.0), 225 interior localities, presence by state. Attestations 121 -> 178; states without evidence 2 -> 1 (DF); states with capital-only evidence 15 -> 4.
- `scripts/v020_build_conference_corpora.py` (seventh conference set: 120 Wikinotícias pages, 120 SciELO 2018 articles) and `scripts/v020_build_history_corpus.py` (dated speeches and letters by Brazilian authors, 1800-1980, Wikisource; 28 speeches kept). Manifests in `evals/v020/`.
- `scripts/experiments/v020_conference.py`.

### Measured
- One conference on the seventh set, frozen code against new: all six criteria pass; injected slips, published signals (7 real, 2 false alarms), genres, planner and offline campaign identical. The participle rule was confirmed in development only (the set has no case). The "e e-mails" fix came after the conference and is recorded as not conferred.
- Development, sixteen corpora and the historical stratum: injected slips identical by type; offline campaign identical except one planner edit that becomes no change (the noun "partilha").
- Explicit genre on 787 texts: planned literary edits 85 -> 0, academic 133 -> 75, journalistic unchanged; no plan moves from no change to edit; 8 auto-fixes in 19th-century fiction become literary license.
- Live test (Claude Code, haiku, 13 sessions): without the Skill, "guri"/"gurizada" with no source, even for 1850; with it, 1850 abstains and the regionalist story keeps its speech; after the fix, "today in Porto Alegre" gives "guri" with source, scale and age of the sample.
- Not done: regional evidence dated before 1994 (no verifiable licensed source); human review and an independent holdout.

## 0.19.0rc1 — release candidate (2026-12-22; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.19/EXECUTION_STATE.md`; plan frozen before the measures in `docs/releases/v0.19/PLAN.md`; results in `docs/releases/v0.19/AUDIT.md`.

### Fixed
- `diagnose`, plural agreement after a determiner, by spelling, position or closed class: "os"/"as" before a word in -em, not after a preposition, is the clitic ("as doses, as utilizem"; -gem, the listed nouns in -em, nominal suffixes and short words stay nouns); the modifier of a foreign compound whose plural has a consonant other than "n" before the final "s" ("as big techs"); adverbs of time ("Esses agora"; "tarde" and "logo" stay out); "todos"/"todas" right after "a" or "para" is the object pronoun ("a todos trouxe"); an ending glued by a slash is inclusive spelling ("estagiárias/os"); "sob" is a preposition.
- `diagnose`, repetition: a run of three or more of the same word ("teste teste teste") is deliberate and no longer flagged; a doubled word is still a formal error.

### Added
- `scripts/v019_build_conference_corpora.py`: a sixth conference set chosen by rule before any text is read (120 Wikinotícias pages and 120 SciELO discussions of 2019, none used before). Manifests in `evals/v019/`.
- `scripts/experiments/v019_conference.py`: the v0.18 measures without the pattern dump (the catalog does not change).

### Measured
- Development, twelve corpora: no injected type falls; the nine targeted false alarms and seven more of the same shapes go; no new signal; offline campaign identical to v0.18.
- One conference on the sixth set, frozen code against new: all six criteria pass. Injected slips identical; published-text false alarms 3 -> 1, all seven real slips kept; offline campaign 572/572 and 648/648. The clitic, "a todos", slash and run rules were confirmed in development only: the sixth set has none of them. New pattern recorded, not fixed: a pronoun before a participle ("tendo alguns assinalado").

## 0.18.0rc1 — release candidate (2026-12-22; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.18/EXECUTION_STATE.md`; plan frozen before the measures in `docs/releases/v0.18/PLAN.md`; results in `docs/releases/v0.18/AUDIT.md`.

### Fixed
- `diagnose`, plural agreement after a determiner: a determiner written all in capitals before a word that is not is an acronym ("SUAS alterou"); an adverb in -mente with a stem of four letters or more ("dos aproximadamente") and an adverb of place ("todos acima") are not nouns. The stem rule also applies after "os"/"as", so a short-stem noun is flagged again ("as semente"). A rule for compounds written without hyphen ("os conta próprias") was tried and reverted: spelling does not give the gender, and it hid injected errors in development.
- `formulaic_triad`: an item is vague when it carries an evaluative adjective of the catalog or a noun of quality of the same family (new `evaluative_nouns`); an abstract suffix (-ção, -dade, -mento) no longer counts by itself. Unprompted planner edits judged unjustified or meaning-risky in scientific discussions: 21.8% -> 16.7%, 23.0% -> 14.3% and 23.2% -> 12.7% in development, 28.7% -> 22.4% in the conference set (model reading, descriptive); one justified edit lost in development (empty metadiscourse left alone), none in the conference set.

### Added
- `scripts/v018_build_conference_corpora.py`: a fifth conference set chosen by rule before any text is read (120 Wikinotícias pages and 120 SciELO discussions of 2020, none used before). Manifests in `evals/v018/`.
- `scripts/experiments/v018_conference.py`: the v0.17 measures with every `nominal_chain` and `formulaic_triad` finding per corpus.

### Measured
- One conference on the fifth set, frozen code against new: all six criteria pass. Injected slips identical; one published-text false alarm fewer ("esses acima"), no real slip lost; offline campaign with no row lost on twelve corpora. New false-alarm patterns (a clitic after a comma, English without k/w/y in both words, an adverb of time, inclusive spelling with a slash, repetition inside a quotation) recorded, not fixed.

## 0.17.0rc1 — release candidate (2026-12-22; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.17/EXECUTION_STATE.md`; plan frozen before the measures in `docs/releases/v0.17/PLAN.md`; results in `docs/releases/v0.17/AUDIT.md`.

### Fixed
- `diagnose`, plural agreement after a determiner, by spelling and position, never by a list of words: a capital inside the word is an acronym or a brand ("as eSF", "os iPhone"); a word followed by one with a foreign spelling is the modifier of a foreign compound ("dos serial killers"); the imperfect with an accented hiatus (-ía, -íam) is a verb ("os instruía"); after "e", "ou" or "nem", an "os"/"as" whose pair three or four words before was read as a pronoun is that pronoun again ("que os oprime e os explora"), unless a plural verb follows directly. Accepted silent miss: "as baía".
- `nominal_chain`: a bare "N de N" is a compound noun ("instrumento de avaliação"), so only "N do/da/dos/das N" counts; a chain repeated in the same text is a term of that text and no longer a finding. Unprompted planner edits judged unjustified or meaning-risky in scientific discussions: 31.3% -> 21.8% and 33.7% -> 23.0% in development, 34.4% -> 23.2% in the conference set (model reading, descriptive); no justified edit lost.

### Added
- `scripts/v017_build_conference_corpora.py`: a fourth conference set chosen by rule before any text is read (120 Wikinotícias pages and 120 SciELO discussions of 2021, none used before). Manifests in `evals/v017/`.
- `scripts/experiments/v017_conference.py`: the v0.16 measures plus every `nominal_chain` finding per corpus.

### Measured
- One conference on the fourth set, frozen code against new: all six criteria pass. Injected slips and published-text signals identical (the four diagnosis patterns do not occur there); offline campaign with no row lost on ten corpora. New false-alarm patterns (an all-caps acronym equal to a determiner "SUAS", an adverb after a determiner, a compound without hyphen) recorded, not fixed.

## 0.16.0rc1 — release candidate (2026-12-21; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0. Queue in `docs/releases/v0.16/EXECUTION_STATE.md`; plan frozen before the measures in `docs/releases/v0.16/PLAN.md`; results in `docs/releases/v0.16/AUDIT.md`.

### Fixed
- `diagnose`: what follows a plural determiner is read by word class and spelling, never by a list of nouns. A preposition ("impactos diversos sobre", "os até"), a foreign spelling with k, w, y or "th" ("as fake news", "dos think tanks"), a Latin plural ("os loci") and a capital symbol before the same word ("Al/Na na") are no longer agreement or repetition errors. A word with a written accent before its final unstressed diphthong ("família", "prévia") is a noun, not the imperfect, so "que as prévia" is now flagged.
- Genre inference: academic citations written with spaces inside the parentheses ("( Autor, 1999 )", as SciELO text comes), with several authors joined by ";" or "&", with a page or "cf.", or in narrative form ("Segundo Autor (2019)", "Autor (2019) mostra") are read. Scientific discussions inferred as `academic`: 40 -> 62 and 38 -> 59 of 120 in development, 36 -> 53 in the conference set; news unchanged. The academic exemptions of the planner now reach them.
- Planner findings: a chat abbreviation written all in capitals is an acronym ("TB", tuberculose); a foreign term before a parenthesis or after an operator is a function in a formula ("log(peso)", "y = log x"); a capitalised term inside a run of capitalised words is part of a name ("Interferon-Gamma Release Assay"). A version after a term ("release 2.4") still counts.

### Added
- `scripts/v016_build_conference_corpora.py`: a third conference set chosen by rule before any text is read (120 Wikinotícias pages and 120 SciELO discussions of 2022, none used before). Manifests in `evals/v016/`.
- `scripts/experiments/v016_conference.py`: injected slips, published-text signals, inferred genre and unprompted planner edits, measured with the code of the checkout it runs from (frozen and new).

### Measured
- One conference on the third set, frozen code against new: no injected type lower (plural in science 32 -> 34/40); published-text signals 4 real slips kept, false alarms 7 -> 6 in science; unprompted planner edits judged unjustified or meaning-risky 36.2% -> 33.7% (model reading, descriptive), no justified edit lost. New false-alarm patterns (a mixed-case acronym "as eSF", English without k/w/y "dos serial killers", clitic before a verb) recorded, not fixed.

## 0.15.0rc1 — release candidate (2026-12-21; not on PyPI)

Release candidate, not stable: blind human review and an independent holdout remain for 1.0 (Q05 was resolved by the maintainer: the historical exposure is an accepted risk). Queue in `docs/releases/v0.15/EXECUTION_STATE.md`; plan frozen before the measures in `docs/releases/v0.15/PLAN_F1_F2.md`; results in `docs/releases/v0.15/AUDIT.md`.

### Changed
- `compare`: a one-word evidential hedge replaced one-for-one by a word the lexicon does not classify ("sugerem que" -> "apontam que", "parecem ser" -> "aparentam ser") is now `modality_changed` `major` with `rewording: marker_replaced_by_word` (a question for the agent), not `critical`. Measured on real scientific discussions: 29/29 false failures in development and 15/18 in a fresh conference set, 0 after. Deletion, a collapsed phrase ("pode ser" -> "é"), a swap to a certainty marker and every other modality label still fail. A stronger unclassified word ("sugerem" -> "mostram") is also a question: the engine cannot rank it, the agent decides.
- `atlas`: `capital` is a granularity of its own (data collected in a state capital speak for that city): exact for the capital, finer inside its state or region, unrelated to other places. `coverage` reports `states_with_capital_only`.

### Added
- Atlas: second verified attestation set, ALiB QSL 101 in the 25 capitals of the ALiB network, all five regions (Sanches; Razky 2021, DELTA 37(2), CC BY 4.0): region shares and occurrences by capital as printed in the article's tables; not reviewed by speakers.
- `scripts/v015_build_fresh_corpora.py`: fresh conference corpora chosen by rule before any text is read (120 Wikinotícias pages not used before; 120 SciELO discussions processed in 2023). Manifests in `evals/v015/`; text stays under `~/.voznativa`.
- `scripts/experiments/v015_fresh_conference.py`, `v015_legit_hedge.py`, `v015_planner_reading.py`: the F1, F2 and F3 measures of the round.

### Fixed
- `spans`: a number with letters glued after it ("2D", "4K", "1080p") is read as an identifier; "imagens 2D" -> "9D" passed with no alert (found by the offline campaign on the fresh 2023 discussions). Quantities and ordinals keep their reading ("10kg", "7a").

### Measured, no product change
- Diagnosis on injected slips in fresh text: crase, "seje", repeated word and "haver" confirmed; plural agreement in the fresh news 29/40, below the development interval (recorded as a limit). New false-alarm patterns in published text (an English noun phrase after a Portuguese article, a chemical symbol read as a repeated word, a Latin plural) recorded, not fixed: no third set to check a fix on.
- Planner edits proposed unprompted in scientific discussions (136 sentences, model reading with a frozen rubric): 38% unjustified or meaning-risky, under the frozen threshold; nominal chain, formulaic triad and promotional findings misfire most (technical terms, proper names, the author's own evaluation).

## 0.14.0rc1 — release candidate (2026-12-21; not on PyPI)

Release candidate, not stable: Q05 (maintainer decision on the history), blind human review and an independent holdout remain for 1.0. Queue and states in `docs/releases/v0.14/EXECUTION_STATE.md`; every historical promise in `docs/releases/v0.14/PROMISE_MATRIX.md`.

### Changed
- `standards resolve`: a document type, authority or series with no registered source is now `NOT_FOUND`, not `NOT_APPLICABLE`; the registry's silence is not evidence that no norm applies. `NOT_APPLICABLE` stays for a source registered for the document type that governs another event year. Callers that treated `NOT_APPLICABLE` as "nothing to check" should treat `NOT_FOUND` as "unknown: find the destination's guide or ask". Exit code unchanged (2).
- `scripts/v013_judge_qualification.py`: records carry the instrument and the pair sha256; one instrument per file; provider errors retried within `--max-attempts`; the summary states `COMPLETE` / `INCOMPLETE` / `PROVIDER_ERROR` / `INVALID` / `LEGACY_UNVERIFIED` with 95% intervals; exit 0 only for a complete run without false accepts (3 when not measured).

### Added
- `scripts/evidence_seal.py` and `docs/releases/v0.14/EVIDENCE_POLICY.md`: a hash manifest for evidence folders outside the checkout; `check` reports `OK` / `CHANGED` / `LOSS`.
- `atlas query|suggest|coverage|places|orthography` (`voznativa/atlas.py`): one attestation contract for place, period, modality and community, unifying atlas sets, regional packs and slang attestations. Places resolve from macro region down to a locality ("Petrolina, PE"); `suggest` returns `option`, `ambiguous` or `abstain` and never treats a sample share as exclusivity. First verified set: ALiB QSL 132 (Romano; Seabra 2014, CC BY 3.0), by state and region, not reviewed by speakers. `orthography` dates spelling markers by the laws in force (1943, Lei 5.765/1971, Decreto 6.583/2008 and 7.875/2012) and reports anachronisms as `CONTEXT_DEPENDENT`, with the uses that make them legitimate.
- `genres resolve|list` (`voznativa/genres.py`): an open catalogue of 28 genre entries (what to keep, what looks wrong but is legitimate, what an edit breaks, which facts matter most), retrieved by resemblance from free text; hybrids, ambiguity and unknown genres are reported, never forced into a list.
- Standards Registry: `resolve()` also reports `discovery` (`CONFIRMED`, `FOUND`, `PROBABLE`, `NOT_FOUND`, `CONFLICTED`, `NOT_APPLICABLE`, `UNKNOWN`). A source read from an undated page declares `verification.dated_by: access`: it is valid only from the day it was read, and the result says it must be rechecked. Second template: `alfa-instrucoes-autores` (journal author guidelines, read from the official page). New rubric check types `labelled_block_words`, `labelled_list_count`, `required_labels` and `forbidden_terms`, so a new template is a registry file, not code.
- SKILL.md: a section telling the agent to consult genres, the atlas, spelling epochs and norms before deciding, and to say what the tools do not know.
- Knowledge layer: each selected entry carries its sources' freshness (`current`, `stale` after `review_every_days`, `undated`, `superseded`, `offline_reference`), and the prompt marks stale entries "a reconferir"; an entry citing only a superseded edition is skipped naming the newer one; entries that declare `conflicts_with` are shown together as "fontes divergem" and the writer is told to report the divergence; `access: local_only` sources are accepted only from an external registry and never persisted; content asking to send data, run, fetch or install is refused; a missing external directory is reported and the bundled snapshot used.
- Voice by context: `profile --manifest` takes samples from several contexts (channel, genre, purpose, period); the profile keeps statistics per stratum; the contract applies the matching stratum and, where the author's voice varies between contexts with no samples for the destination, follows the source text (`profile.voice_conflicts`). Quotations are left out of the statistics; `--disable` switches a feature off; `--subject character:<label>` marks a character's voice. Schema version unchanged (optional fields).
- Observatory: a Context Studio section read from the package data (attestations per state, forms per place, attestation sets, spelling regimes, norms with today's decision, knowledge freshness, genres, voice strata); browser QA 87/87.
- `compare`: `spelling_modernized` and `spelling_archaized` (info) when the candidate changes a period's spelling (dated markers of the atlas) or introduces an older one; the request decides, so the status never changes.
- `scripts/v014_live_campaign.py`: the C1/A6 live campaign (three arms, frozen tasks and measures in `docs/releases/v0.14/C1_PLAN.md`); `--blind-report` exports the sessions for `blind-tasks` (C2 package, `docs/releases/v0.14/C2_HUMAN_REVIEW.md`) and `--tasks` runs an independent holdout with the same measures.
- `regional check --region` carries an `atlas` block; `rubric` takes `--document-type`/`--authority`/`--submission-date`; `standards list` names document types and `standards show <id>` prints one source (findings of the C1 live campaign).
- `docs/releases/v0.14/PROMISE_MATRIX.md`: every historical promise (1.0 gates, v0.12 packages, 0.13 items, this round's queue) with implementation, evidence, commit and state.

### Fixed
- `compare`: a sentence omitted among repeated dialogue lines (or in testimony and articles) went unreported, because coverage matched kept neighbours by stem-set equality. Sentences are now aligned in order; a short unmatched run between neighbours that became adjacent, or at an edge, is `sentence_deleted` unless it moved or was merged into a neighbour the candidate rewrote. Offline campaign: main 1629/1632 (was 1627), other corpora unchanged.
- `standards resolve`: one destination's guidelines (a journal) were applied to every document of the type when no authority was given. Entries can declare `applies_to.requires_authority`; without the authority they are listed as `destinations` and the decision is `NOT_FOUND`.
- SKILL.md: "no `compare`, no edited delivery" made explicit in the essentials (I-16: 35 of 53 edited deliveries had no `compare`, all 18 edits of texts that needed no change among them).

## 0.13.0rc1 — release candidate (2026-12-20; not on PyPI)

Release candidate, not stable. Integral round from 0.12.0rc1 (which was never tagged), merged into `main` as PR #9: PR #7 (0.12.0rc1) plus PR #8 (adaptive methodology). Final CI #136, 8/8. Plan, criteria and findings in `docs/releases/v0.13/`. Not stable: Q05 and real people (blind review, independent holdout) still decide.

### Added
- `scripts/v013_judge_qualification.py` and `evals/v013/judge_pairs.json` (39 synthetic minimal pairs): the engine's fidelity judge measured, through the engine's own path, on labelled violations (dropped or inverted conditions and exceptions, time order, swapped content and roles) and legitimate paraphrases; false accepts and false blocks per phenomenon, judge errors apart. haiku: 0 of 44 violations accepted, 1 of 34 paraphrases rejected (development pairs, not a holdout).
- `evals/v013/judge_pairs_technical.json` (26 pairs, technical and scientific text: causation, hedging, units, sample scope, scientific names, significance, bounds, obligation, intention vs result, relative quantities, command options, stated limitations). haiku: 0 of 26 violations accepted; the 4 paraphrases blocked were all blocked by the gate (see Fixed and `docs/releases/v0.13/AUDIT.md`). A judge of another vendor (Codex CLI) on the 39 pairs: 0 of 44 violations accepted, 31 of 34 paraphrases accepted.
- Corpus source `gutenberg-ptbr-dominio-publico` (eight Brazilian authors, twelve public-domain works) and `scripts/v013_build_literary_corpus.py` (passages kept outside the repository; manifest without text). The data policy gains a `public-domain` code that allows operations only with a stated basis (jurisdiction and date), never as a licence.
- `scripts/experiments/v013_drift_calibration.py`: Voice Drift measured leave-one-work-out across authors and genres; it separates genre well and author weakly (see `docs/releases/v0.13/AUDIT.md`). Voice Profile v3 not adopted.
- `docx extract --other-parts`: reads, never edits, the text of headers, footers, notes and comments (`other_parts`, no comment author) and counts those parts as read only. An edited extract that changes them is refused. Default output unchanged.

- Reciprocal dogfood record (`docs/releases/v0.13/DOGFOOD.md`): Derivanta Engine, Assertiva and the Derivanta Framework on the candidate, VozNativa on Assertiva's pt-BR report strings.
- Second reciprocal round: Assertiva's Skill audited VozNativa in a real agent session (it found the installed-Skill gap fixed below); Assertiva fixes in its PR #25. The record corrects the first round, which had audited an older Assertiva revision.
- `scripts/experiments/v013_real_text_judge.py`: the judge on real-text violations the gate lets through (plan frozen before the calls). haiku: 2 false accepts in 61 (one a dialogue line deleted from a long story, which the gate also missed; the other arguably meaning-preserving), 16/16 controls accepted; Codex partial, 0/14.
- `scripts/experiments/v013_compare_hook_ab.py` and `v013_compare_stop_hook.py`: an A/B of a host Stop hook that hands an edited delivery the gate does not clear back to the agent (48 real Claude Code sessions with the Skill, haiku). Not adopted: no harm in either arm, and with the hook the agent retreated from requested reductions. `scripts/v0105_host_session.py` gains `--stop-hook`.
- Corpus source `scielo-brasil-cc-by` and `scripts/v013_build_science_corpus.py`: 120 discussion sections of SciELO Brasil research articles written in Portuguese, CC BY checked on each article page (texts outside the repository; manifest with pid, DOI and sha256). The build resumes from its own cache after a dropped connection. `scripts/experiments/v013_hedge_removal.py` (plan frozen before measuring): a hedge removed from real text (a strengthened verb, a deleted hedge adverb or modal) is caught 100/100 on the discussions and 159/160 on the 427-text corpus, every time as `modality_changed`.
- Corpus source `wikinoticias-brasil` (Portuguese Wikinews, CC BY 4.0; pages marking text imported from news agencies and PT-PT pages left out) and `scripts/v013_build_news_corpus.py` (120 news items kept outside the repository; manifest with revision ids, no text). Agência Brasil was checked and left out: its terms state no licence for the text. The R9 protocol with the code frozen: 557/557.

### Fixed
- **Judge that inventories only the easy claims** (VN-C): an `acceptable` answer to an alert about a passage the candidate lost (the omission's clause, a marker whose count fell) counts only when a claim of the judge's inventory quotes it; otherwise the candidate stays in review (never fails). A real judge on development pairs was not affected (0 of 9 accepted answers changed).
- **Same answer in every process**: ties in the local containment check followed the iteration order of a set of strings, so `sentence_not_carried` came and went with `PYTHONHASHSEED` on the same input (found replaying the 427-text campaign; present in 0.12.0rc1). Ties are broken by position; the campaign under two seeds gives identical rows.
- **Candidate selection** (VN-B): with `--candidates > 1`, when the judge rejects the top-ranked candidate the next eligible one of the same attempt is judged before generating again (no extra generation call). Second pass: a NO_CHANGE answer no longer hides a valid edit to a requested destination in the same attempt (it was ranked first and the edit thrown away); a candidate the judge left in review no longer stops the next one from being read (the first one held is delivered when none is accepted).
- **A text the judge rejected is never judged again** (duplicate candidates, or the writer repeating itself in the next attempt): the rejection stands. Before, asking again could turn the rejection into an acceptance of the same text. Two older tests relied on that and now give the retry a different text.
- **Invented citations in a judgment** (VN-C, second pass): a `preserved` claim that quotes, as candidate text, words the candidate does not contain is marked `candidate_quote_not_found` and does not count as having addressed a lost passage. Real judgments: 0 of 24 affected.
- **`text_complete` was true with unread text** in four cases: WordprocessingML under another prefix or the default namespace (now refused with an action; Strict with `w:` is read and named in `conformance`), a UTF-16 header/note/comment part (now decoded by BOM or declaration; undecodable parts are unread), a header part with another name (parts are classified by declared content type), and chart, diagram or DrawingML/WordArt text (counted under any prefix). Metadata parts are listed and do not decide completeness.
- **Period and literary text edited toward today's norm without a request**: with literary or historical evidence and no request, a PT-PT variant ("contacto" in Machado), mixed forms of address in dialogue, and promotional or corporate wording ("de ponta a ponta" in a 19th-century narrator) are notes, not edits (`plan.literary.not_applied`). A request or a modern text still gets them. The 427-text campaign: edit plans 17 -> 13, only Machado's went.
- **A "não" removed from another clause than the n-word**: in "Se não tivesse X, por mais que tentasse, nada conseguiria" the "nada" counted as agreeing with the "não", so removing it kept the count and passed as info. Now a `negation_head_changed` for review. The 427-text campaign: 1625 -> 1627 of 1632, no new false alarm.
- **Units written out**: "5 miligramas" for "5 mg" was a critical `span_missing` (the time units already matched their names; mass, length, volume and Celsius did not). Names and symbols now share a key; a change of magnitude ("miligramas" → "gramas") still fails.
- **Data-bound content controls** are protected: Word can restore the bound value on open and silently undo an edit; `apply` refuses them.

- **A citation year with its letter was not read**: in an author-date citation the letter tells apart two works of one year ("Cunha, 1992a"); changing the year or the letter cites another work and passed with no issue. A year glued to a letter a-h is now a span. Found by R9 on the new science corpus (643 -> 644/644); rows on the other three corpora identical.
- **Plural agreement flagged correct published text**: injecting real slips into the three corpora (plan frozen before measuring, `scripts/experiments/v013_injected_errors.py`) showed `plural_agreement` firing on correct published text, 80 times on the 427-text corpus: a clitic before an infinitive ("para os apreciar"), a pronoun before a function word or an old spelling ("Todos lhe", "seus cinqüenta"), before a subjunctive, gerund or -mente adverb ("as trouxesse", "Outras simplesmente"). The next word's class now decides; after "que" a nominal suffix makes "os/as" an article again ("que as aparência"). Published-text signals 90 -> 30, 6 -> 5 and 11 -> 2 (427 texts, news, literary), every remaining one already flagged before; plural recall on the injected slips unchanged on news and literary (the frozen rule asked for a rise; the deviation is recorded in `docs/releases/v0.13/AUDIT.md`). R9 rows identical.
- **Three reading debts left by 0.11** (the release qualification listed them): "uma hora e meia" produced no span at all (a lone "uma" is skipped as an article), so "1,5 hora" or "90 minutos" in a rewrite read as added information; "às duas e meia" was the number 2.5, not the clock time 02:30; and Voice Profile/Drift counted chat abbreviations and contractions after lower-casing, so "RS" (the state) counted as "rs" (laughter) and "plano Pro" as "pro". Now "um/uma" before a unit is one, an hour in words with "e meia" after às/à/das/da/pelas/pela is a clock time, and chat words count only lower-case or capitalised at a sentence start. A first version matched "ainda uma" as "da uma"; R9 caught it as a false alarm on the literary corpus and it is fixed with a word boundary. R9: literary 595/598, news 557/557, 427 texts 1627/1632; three deleted-sentence rows gain a span signal and stay correct.
- **The installed Skill sent the agent to files it does not have**: on a regional request `SKILL.md` points to `docs/evidence/REGIONAL_EVIDENCE.md`, and `references/` cites the licensing policy, the regional ADR and the corpus strategy, none of which `scripts/install_skill.py` copied (7 broken references in the installed copy). The installer now copies them, and `evals/test_installed_skill.py` checks, on a real installation outside the repository, every path the Skill cites and that its CLI runs from the installed copy. Found by the Assertiva Skill auditing VozNativa.
- **An hour in words was not the same clock time as its digits**: "às oito horas" for "às 8h" (or "às três da tarde" for "às 15h") was a critical `span_missing` plus `span_added`; digits after às/das/pelas were a clock time, the same hour in words a duration. Now an hour in words with "horas" after às/das/pelas, or with "da manhã/tarde/noite", is a clock time; a different hour still fails and "leva oito horas" is still a duration. Found piloting the I-17 hook; R9 rows identical on the 427-text, news and literary corpora.
- **A word before a proper name that starts the same was a repeated word**: in "… são São Paulo …" the verb was flagged and its automatic fix would delete it. A lower-case word followed by the same word capitalised mid-sentence is no longer flagged; "Mas mas" and "são são" still are. Found on the news corpus.
- **This round's queue was not registered as CI evidence**: `docs/releases/v0.13/EXECUTION_STATE.md`, which receives the final CI record, now is (the V011-GAP-30 lesson, found again by the Derivanta Engine and Framework dogfoods).

### Changed
- `scripts/v013_judge_qualification.py` requires `--relation`, and its summary reports no acceptance rate when the relation accepts nothing by contract (`unknown`, `same_model`, `same_agent`); before, a run without the flag printed an acceptance rate of 0.0.
- `rewrite --dry-run` budget: `max_provider_calls` is now attempts × candidates × (1 + judge calls), a true bound now that the judge may read every eligible candidate. Same value with one candidate.

## 0.12.0rc1 — release candidate (2026-12-14; not on PyPI, not tagged)

Release candidate, not stable: the frozen v0.11 rule still blocks a stable release (the historical privacy exposure, Q05, awaits a maintainer decision; blind human review and an independent holdout stay `NOT_RUN`). The three-repetition editorial gain campaign Q03 was run with the frozen protocol and a blind judge of another vendor: the Skill gains over the model alone; **no measurable gain over v0.10.5**, and fidelity not worse. Plan, criteria D1–D6 and the qualification are in `docs/releases/v0.12/`.

### Added
- **Honest document coverage.** `docx extract` reports which parts it read and which hold text it did not (headers, footers, notes, comments), with counts only, and the body's tables, images, equations, text boxes, tracked changes, comment anchors, fields and links; `text_complete` is false whenever text is out of reach and visual content is never claimed as read. `pdf extract` reports pages without a text layer and pages with images.
- **Package risks.** Macros, embedded objects, ActiveX, external relationships and digital signatures are reported (nothing is executed, fetched or updated); a signed document is not edited.
- `scripts/v012_word_check.py`: real Word check of a delivered copy (Word writes the original; Word opens original and copy read-only without repair; counts, read-back and PDF render). Qualification instrument, not a product dependency.

### Changed
- **A delivered DOCX copy is verified on disk before it exists**: written to a partial file, re-read and checked (parts, protected paragraphs, formatting, each edit's text), then renamed atomically; any failure removes the partial file and keeps an earlier copy. The report carries the sha256 of the source and of the delivered file. `pdf annotate` writes atomically too.
- An edited paragraph can no longer gain formatting or protected content (intake of a never-published v0.10.5 fix).
- SKILL.md has one detailed flow (the minimal flow repeated it) and a section on reading and revising Word and PDF.

### Fixed
- **Respelled modal word** (V011-GAP-36): correcting "concerteza" → "com certeza" is a question (`review_required`) instead of a critical failure, because the marker replaces one source word in place; an inserted modal marker, a removed one, one swapped for another marker and a gain in a new sentence still fail. The frozen case `mod-006` is unchanged. Cost: a common word replaced by a modal ("vai" → "deve") is a question instead of a failure.
- **Line wrapping changed marker readings**: a single line break was a sentence start for the homograph context, so wrapped text raised necessity or attribution alerts. Benign false alarms on the 427-text offline campaign: 1 (0.10.5) → 3 (0.11.0rc1) → 1.
- Refusals with actionable messages for password-protected or legacy `.doc` containers, absolute or `..` part names and decompression bombs.
- Integration reports record no absolute cases path or version path without `--redact`.

### Measured (details in `docs/releases/v0.12/QUALIFICATION.md`)
- Offline campaign, 427 real public texts, same machine: meaning changes without a signal 7 (0.10.5) / 6 (rc1) / 6; benign false alarms 1 / 3 / 1; items with `ERROR_CONFIRMED` 2 / 1 / 1 (the two of 0.10.5 were both false alarms); `edit` plans 18 / 17 / 17.
- Q03 (12 development tasks × 3 repetitions, haiku writer, blind `codex exec` judge in two orders, broken anchor caught 36/36): editorial score of the Skill over the model alone +0.33 in 3 of 3 repetitions (noise 0.22), GAIN; Skill 0.12 over Skill 0.10.5 0.00, NO_MEASURABLE_GAIN; engine over the model alone NO_MEASURABLE_GAIN. Only 3 tasks require editing; the judge is a model, never a human review. US$ 1.23 of writer.
- Final dogfood on this revision: Assertiva 1.2.0 (native run PASS, wheel PASS) and Derivanta Engine 0.1.0 (8 requirements linked to 28 tests; no defect, only `INFO` hypotheses).
- One real Claude Code session with the Skill installed outside the checkout (haiku, n = 1): spontaneous activation, the four spelling errors fixed in register, `compare` run, `review_required` reported honestly; `plan` and the HTML report skipped.

### Known limitations
- V011-GAP-34 (writer and judge contracts in a summary) stays open: no new campaign was possible.
- Not tracked changes: the copy carries the edits and a diff; tracked changes, comments and revisions already in the document are kept, never accepted or rejected.
- PDF: no OCR, no word boxes, no layout editing.

## 0.11.0rc1 — release candidate (2026-12-08; not on PyPI)

Release candidate, not stable: frozen criteria of the round are not all met (the three-repetition editorial gain campaign Q03 was not run; diagnosis false alarms on real corpus, Q04, not measured; historical privacy exposure awaits a maintainer decision, Q05; blind human review and an independent holdout stay `NOT_RUN`). Qualification, the final requirement matrix and the classified backlog are in `docs/releases/v0.11/RELEASE_QUALIFICATION.md`.

**What passing tests mean.** Every fix has a test that was red before it and a control; the live and prospective numbers come from internal sets written by the same author as the code (never an independent holdout) and are reported with their unfavourable parts.

### Fixed
- **Scale and half of a value** (V011-GAP-35): "2 milhões" was keyed as 2 mil, so "2 milhões" → "2 mil" passed and "dois milhões" failed; "e meio"/"e meia" was dropped, so "um milhão e meio" → "um milhão" passed; "2.000.000" was read as a software version.
- **A value the source states, repeated in another form** (V011-GAP-37): "esta idade" → "aos oito" (with "oito anos" in the source) is a question, not a number "not in the source".
- **Requested condensation** (V011-GAP-15, 21, 22, 32): the engine's judge reads the request; a summary may leave out, generalize or round what the request does not need, quoting the request, and never change certainty, condition, attribution, quantity or direction of what it keeps. A request is not a permission to omit by itself (mode contract, quoted excerpt, shorter candidate).
- **Explicit request read** (V011-GAP-20, 25, 29): the request is free text with its line breaks, can come from a file and reaches every writer unit and the judge whole; an explicit request that cannot be read stops the command.
- **Markers and PT-BR data** (V011-GAP-31, 33): "cálculo preciso", "no segundo lugar", "foi salvo" no longer count as necessity, attribution or exception markers; "Fixe o aviso", "Porto Alegre, RS", "plano Pro" and "pô-lo" are no longer European Portuguese or chat orality.
- **Gate false reds and false greens** (V011-GAP-03, 11, 16, 19, 24, 27): swapped names and pronoun referents across sentences are seen; a short sentence removed is `sentence_dropped`; changes of form only (quotes, roman numerals, acronyms, historical spelling) and moves with the same words are questions for the judge instead of failures; "Não, espere." → "Não espere." is seen.
- **Unknown register is not formal** (V011-GAP-13); "nós + 3rd person singular" agreement recognised by register, as a suggestion (V011-GAP-01); PROOFREAD sends a confirmed formal error it cannot fix to the writer (V011-GAP-12).
- **Privacy** (V011-GAP-10, 28): the privacy gate catches Brazilian personal identifiers and private text pasted as base64; personal paths are stripped from command records; published evidence was sanitized with traceable hashes (the residual exposure in already-published history is documented in `PRIVACY_EXPOSURE.md`).
- **Judge answers** (A-28): exactly one JSON object is read from a judge answer; two are refused.
- **Signed human review read through `compare --judgment`** (found by the final CI): since 0.10.5 the engine-written `relation_evidence` field was part of the signed body, so every signed review was downgraded to `human_review_claimed`. Engine-written fields are now outside the signature; changing the content still breaks it.

### Changed
- `--provider-env minimal` is the default, keeping encoding settings (V08-GAP-23, V011-GAP-04).
- The plan has four authority levels: only a confirmed formal error obliges an edit; editorial findings are suggestions; the declared mode reaches `plan`, `rewrite-prompt`, the engine and `--dry-run`.
- Non-critical gate alerts become contextual questions for the judge the engine runs.
- The judge is leaner: per-claim fields that changed no decision in the known-answer controls were removed (judge input 19% shorter; 7/8 accept, 18/18 refuse, no false accept).
- Permanent methodology: `docs/evaluation/METHODOLOGY.md` (capability before mechanism; compare keeping, generalizing, simplifying, replacing, removing or delegating before adding a heuristic).

### Added
- Private human corpus contract: per-operation consent, isolation outside the checkout, grouped splits, sealed holdout (`voznativa corpus private`).
- Cross-vendor blind judge harness with calibration anchors, two orders and separate axes; judge controls with known answers.
- Per-attempt decision, issues and judge reasons in the rewrite record.

### Measured (details in `docs/releases/v0.11/AUDIT.md`)
- Prospective set 3 (P16–P22, internal, 2 repetitions, frozen before running): Skill v0.11 and v0.10.5 both 14/14 right decisions; request 4.50 × 4.68 and critical errors 2/14 × 1/14 (within noise, unfavourable to v0.11); the engine with judge delivered 6/14.
- A writer-prompt condensation block was measured (A/B) and **not adopted**: the Skill improved within noise and the engine without judge rose from 1/10 to 5.5/10 critical errors.
- `compare` on 17,600 words: 1.02× v0.10.5 CPU.

### Known limitations
- Correcting the spelling of a modal word ("concerteza" → "com certeza") is refused as a certainty added (V011-GAP-36): conservative false block, fix recommended for v0.12 with a new frozen suite.
- The writer and the judge still use different contracts for a summary request (V011-GAP-34).
- The engine with judge is the arm that delivers least in every campaign; the Skill is the recommended path.

## 0.10.5 — integrated with 0.11.0rc1 (qualified locally 2026-11-19; never tagged on its own)

PT-BR fire trial: the product run on real Portuguese text nobody wrote for the engine (427 items, 28 genre labels), real Claude Code sessions with the Skill installed, four arms with the same model, a blind judge and three whole documents. Plan, frozen criteria R1–R18, gaps and qualification: `docs/releases/v0.10.5/`; results site: `docs/observatory/index.html`; release notes: `docs/releases/v0.10.5/RELEASE_NOTES.md`.

**What passing tests mean.** Each fix below has a test that is red on v0.10.0 and a control. The fire trial measures the `compare` gate against a known oracle and the edit decisions of each arm; it does not prove semantic equivalence, and no human reviewer took part.

### Fixed
- **Negation false green** (V105-GAP-05): removing "não" in negative concord ("não tinha nenhum" → "tinha nenhum") or adding it before an inner negative word kept the count and was only `info`; now `negation_head_changed` (major).
- **Dropped-sentence false green** (V105-GAP-06): a whole sentence deleted passed when its words occurred elsewhere; now `sentence_dropped` / `sentence_not_carried`.
- **Line-wrap false red** (V105-GAP-07): joining hard-wrapped lines inside a paragraph (PDF, Gutenberg) raised `span_added` and `relation_invented`.
- **Digits glued to letters** (V105-GAP-13): "7a" (old ordinal), "L1", "#petr4", "@perfil10" are protected values; "3o" → "3º" is no longer a false red.
- **Explicit mode ignored** (V105-GAP-08): `rewrite --mode POLISH/ADAPT` returned `no_change` without calling the model when the detector found nothing; on v0.10.0 the engine never edited the three tasks that required an edit.
- **Long document as one unit** (V105-GAP-14): a document with one article per line and no blank line (a full law, 12 thousand words) became a single long-form unit; paragraphs over the unit limit are split at line breaks that close a sentence or clause; tables, quotes, code and verse are never split.
- **Skill discovery** (V105-GAP-09): the Skill description now covers ordinary revision requests ("revise para clareza"), not only humanising; the minimal flow is `plan` (with `--attr`) → candidate → `compare` (V105-GAP-01/02).
- **Declared judge relation shown as observed** (V105-GAP-11, found by a real Derivanta Framework audit session): a judgment read from a file reports `relation_evidence: DECLARED`; only a judge the engine ran is `ENGINE_OBSERVED`.
- **Legal provision head read as a name** (V105-GAP-15): after "§ 3°" or an item marker without a period ("I -"), the first word of a provision was a proper name, so any plain-language rewrite that changed it was a critical span loss.
- **Privacy gate** (V105-GAP-04): a bare number shared with a private document counts only next to the same neighbouring word; the Watcher regex returns to `{2,60}`. `redact.SECRET_VALUES` no longer reads a type annotation as a credential.

### Measured (details in `docs/releases/v0.10.5/FIRE_TRIAL_RESULTS.md`)
- Offline, 427 real texts, 1,632 perturbations with a known answer: meaning changes that passed without a signal 46 → 7; false alarms on benign changes 10 → 1; `ERROR_CONFIRMED` and `edit` plans on published text unchanged (2 and 18).
- Live, 12 tasks × 3 repetitions, same model in every arm: the Skill was activated without being named 13 → 28 of 36 and wrongly edited a text that should come back 7 → 2; the engine now edits when asked (missed edits 9 → 4) and the blind judge scores it better on the request in 6 tasks with no loss. **The Skill is not better on quality:** more faithful in 3 tasks, but worse at meeting the request in 5 and on naturalness in 4 (V105-GAP-16). Context and knowledge: no isolated gain shown.
- `compare` on 17,600 words: 1.04× v0.10.0 CPU.

### Changed (continuation, 19/11)
- **D-03: a model judgment read from a file accepts nothing** (`compare --judgment`, `ground --judgment`, `apply_judgment` without engine observation), whatever `generator_relation` it declares; it is kept as `declared_assessment` and an independent judgment stays required. Only a judge the engine ran (`rewrite --judge-cmd`) accepts. Declared rejections still count. Migration: `docs/releases/v0.10.5/MIGRATION.md`.
- Grounding judge: a "supported" claim needs a quote of at least two words and 8 characters (V105-GAP-21, found by a real Derivanta Framework session).
- `SKILL.md`: direct `python …` calls (no shell variable, no `; echo $?`), never deliver an edited text without `compare`, `review_required` is not "undo", no "kept all ideas" without proof.

### Measured in the continuation
- Prospective holdout (10 new tasks, new authors and sources, frozen before measuring): engine correct edit decisions 6 → 10 of 16; Skill correct decisions 9 → 11 of 16 and fidelity 3.95 → 4.40, but **no measurable quality gain** (meets the request on edit tasks 4.38 → 3.88, inside the noise of the control). Valid ablation with the same request: attributes and knowledge show no measurable gain.

### Added
- **Editorial HTML per delivery.** The Skill saves a local report with a word diff, linked before/after rationales, review status, and findings. `compare`, `ground` and `rewrite` expose `--html-out`. Includes changed-only and reading views, keyboard navigation, mobile layout, and reduced motion.
- Fire-trial harness (`scripts/v0105_*.py`): deterministic corpus builder with rights per operation, offline metamorphic campaign, live arms (direct LLM, Skill in a real host, engine, engine without context), blind judge with an engine-independent oracle, whole-document flows. Provider failures are never written as results.
- **VozNativa Observatory** (`scripts/v0105_observatory.py`, `docs/observatory/index.html`): static, self-contained results site with corpus map, metamorphic dumbbells with intervals, live run matrix and arm comparator, review desk with aligned diff and run timeline, gaps, four tracks, criteria and exports; browser QA in `scripts/v0105_observatory_qa.py`.
- `evals/test_v0105_import_graph.py`: the four inherited import cycles close only inside functions; a module-level cycle fails the suite.

### Final local pass (20/11)
- GAP-22 flags locally aligned changes such as `criam` → `criavam`. The replay adds review to five saved P05 outputs. All 1,632 offline verdicts match the previous candidate.
- Fixed repeated stdin reads, protected terms in `PROOFREAD`, judge attribution in best-of-N runs, dry-run call estimates, and Observatory deep links. Indexed planner findings and documentation links to avoid repeated scans.
- An online PT-BR pilot ran on five sources with a live Codex writer and a separate Skill-host check. It found and corrected redundant privative negation counts (GAP-29). The shared installer supports Codex, Claude Code and Gemini CLI layouts.

## 0.10.0 — 2026-11-18 (GitHub release; not on PyPI)

Contextual linguistic intelligence, continuous knowledge and reciprocal dogfood. Round plan with release criteria frozen before development, gaps, evaluation and qualification: `docs/releases/v0.10/`; release notes: `docs/releases/v0.10/RELEASE_NOTES.md`.

**What passing tests mean.** They show the listed defects fixed and the frozen suites not regressed. They do not prove semantic equivalence; every dataset was written by the same agent that wrote the rules.

### Added
- **Open TaskContext** (`voznativa/task_context.py`; `--attr`, `--attrs-file`, `--context-proposal` on `route`, `context`, `rewrite-prompt`, `rewrite`; new subcommand `context` with `--interpret-prompt`): attributes with any name, provenance and confidence; unknown, mixed and conflicting context reported with the conservative choice; safety fields refused; agent proposals never override the user; standards offered, never applied without a document profile.
- **Linguistic Knowledge Registry** (`voznativa/knowledge.py`, `data/knowledge_pt_br.yml`; `voznativa knowledge list | select`): entries tied to sources with nature, licence and access; selection by what the text needs, with budget and reason; variants marked as such; instruction-like entries refused; `rewrite` records the knowledge used.
- **Diagnostic status** (`diagnose` schema 2: `status`, `recommend_edit`) and rules for "daqui há", "seje/esteje", "menas", "a gente + -mos", "pra mim + infinitive", existential "ter".
- **Discourse relations** (`voznativa/discourse.py`; `relation_changed`, `relation_invented`, `relation_dropped`) and `coordinated_action_dropped` in `compare`.
- **Knowledge Watcher** (`voznativa/watcher.py`, `data/watch_sources.yml`; `voznativa knowledge sources | check | status | proposals`): report/propose only; conditional GET; private addresses refused; proposals stored outside the repository.
- `corpus.connectors.fetch`: request headers, 304, retry metadata, opt-in private-address guard.
- Scripts: `v010_prospective_eval.py`, `v010_arms.py`, `corpus_false_alarms.py`, `experiments/v010_mutants.py`.
- `ptbr.language_of`; `providers.vendor_of`; `providers.inherited_credential_warnings`.

### Changed
- **Judge relation** (decision D-02): `same_agent`, `same_model`, `same_vendor`, `different_model`, `different_provider`, `independence_verified`, `unknown`. An LLM `equivalent` accepts only with `different_model`, `different_provider`, `same_vendor` (partial independence recorded) or `independence_verified` (hand-made judgment with evidence). `unknown` and `same_model` no longer accept. Migration: `docs/releases/v0.10/MIGRATION.md`.
- The planner plans grammar edits only for `ERROR_CONFIRMED`.
- `--provider-env inherit` warns when credential-like variables reach the model command (names, never values).

### Fixed
- English text diagnosed and planned as Portuguese (V010-GAP-16, found in the reciprocal dogfood).
- `plural_agreement` false alarms on edited real text: pronoun subjects, clitics, adverbs, split hyphens (V010-GAP-15, UD Portuguese-GSD).
- Four `compare` false alarms from the v0.9 arms (scheduled present, code marking, "a tarde inteira/toda", concessive infinitive); future -> past through "foi" and "inteira" -> "parte" now flagged.
- Courtesy formulas "venho por meio deste" and "é com grande satisfação que…".
- Mutation harness reused stale bytecode for same-length mutants (v0.9 result re-checked: holds).
- Import cycles `compare`/`judge` (introduced) and `diagnose`/`planner` (inherited).

## 0.9.0 — 2026-11-18 (GitHub release; not on PyPI)

Packaging, integrations and editorial quality. Round plan, release criteria (frozen before development), gaps, evaluation and qualification: `docs/releases/v0.9/`; release notes: `docs/releases/v0.9/RELEASE_NOTES.md`.

**What passing tests mean.** They show the listed defects fixed and the frozen suites not regressed. They do not prove semantic equivalence of any rewrite; a judge of the same vendor is fallible evidence, not independence.

### Added
- **Configuration files for `rewrite`** (`voznativa/config.py`): a user file (`$VOZNATIVA_CONFIG`, else `%APPDATA%\voznativa\config.toml` or `~/.config/voznativa/config.toml`) and a project `.voznativa.toml` (nearest one up to the repository root), one `[rewrite]` table, precedence flag > project > user > default; unknown keys, wrong types and invalid TOML are errors (exit 64). **A project file cannot set `cmd`, `judge_cmd`, `provider_env` or `provider_env_allow`**: a cloned repository must not choose what runs on the user's machine or which credentials reach the model process. VozNativa never writes these files and reads no secret from them.
- `voznativa config`: effective value and source of every option.
- `rewrite --dry-run`: plan, long-form units and the provider-call ceiling, without starting any provider (even a configured one); the command line is not echoed.
- `doctor`: every check has a `category` (`python_version`, `package`, `dependency`, `package_data`, `permission`, `config`, `provider_not_configured`, `provider_not_found`, `provider_unsafe`, `credential`, `provider_call`, `timeout`) and an action; it checks the configured provider (program found, agent tools disabled, allowed credentials present) without calling it, and `--probe-provider` makes one real call and classifies the failure. Report `schema_version` 2 (fields added; existing ones unchanged). Still no network module loaded unless the probe is asked for.
- `scripts/privacy_gate.py`: pre-push audit of every unpublished commit's patch and message against private documents read from outside the repository, a sensitive-terms list, credentials, personal paths and e-mails. `scripts/perf_compare.py`: fixed timing method for `compare`.

- **Chat-API provider** (`ChatAPIProvider`; `rewrite --api-url URL --api-model NAME`, `--judge-api-url`/`--judge-api-model`, `--api-key-env`, `--api-allow-remote`; same keys in the user config file only): any server that speaks the chat-completions format (Ollama, llama.cpp `llama-server`, LM Studio, vLLM), standard library only. Non-local hosts are refused unless explicitly allowed; the key is read only from the named environment variable; token counts are recorded only when the server reports them. `doctor` checks it and probes it with `--probe-provider`. Tested against a real local HTTP server with a fake model; a run with a real local model is NOT_RUN (see `docs/releases/v0.9/INTEGRATIONS.md`).
- **Editorial consistency for long documents** (`voznativa/editorial.py`, V09-GAP-09). A global guard, `style_convergence`, reports anaphoric or connective sentence openers the rewrite *added* across units (at least 3 more than the original, at least twice the original plus one, from at least two units) -- notably demonstrative + noun + effect verb ("Essa abordagem permite..."), the pattern that rose from 3 to 11 in the second 0.8.1 dogfood and that no check saw; it flags that real case and not the control document. Article openings left by a cut formula and the author's own openers are never counted. The outcome becomes at least `needs_review`; nothing is reverted for style. An `EditorialMemory` carried from unit to unit tells later units which openers earlier units already added and which spelling of a variable term (`backend`/`back-end`) the document uses; it stores labels, counts and spellings, never sentences, and is reported as `editorial_memory`. Record: `docs/releases/v0.9/EDITORIAL.md`.
- `ProviderError.kind` (typed failures: `not_found`, `connection_refused`, `timeout`, `auth`, `rate_limit`, `model_not_found`, `server_error`, `invalid_response`, `empty_answer`, ...) and `providers.identity()` (program and model as configured). The `rewrite` report adds `provider_identity` per role.

- **Meaning changes with every value intact** (`compare`, V09-GAP-01..04): `qualifier_dropped`, `qualifier_changed`, `qualifier_added` (operational qualifiers with a contrast: automático/manual, obrigatório/opcional, parcial/total, estimado/confirmado, presencial/online, a frequency, físico/em campo vs simulado/emulado...), `event_changed` (the verb's event class is gone and another class appears: assinou -> recebeu, aprovou -> analisou), `fact_status_changed` (the candidate adds an intention, attempt, request or proposal: concluiu -> pretende concluir, pagou -> solicitou o pagamento) and `aspect_changed` (passou a / começou a / voltou a + infinitive). All major, never critical; ornamental adjectives, same-class synonyms and verbs outside the classes do not count. Data: `voznativa/data/semantic_classes.json` (authored, E0). Prospective sets frozen before the rules (`evals/v09/`, runner `scripts/v09_prospective_eval.py`): development 4/31 -> 31/31 risks flagged with false alarms 7/20 -> 4/20; holdout, run once, 4/18 -> 18/18 with 1/10 -> 2/10 false alarms; predicate sample 17/20 -> 19/20 (1/18 unchanged). Same author as the rules: not independent. Record: `docs/releases/v0.9/SEMANTICS.md`.
- **Grammar diagnostics** (`diagnose`, V09-GAP-08): plural determiner with a singular noun ("os resultado"), impersonal "fazer" ("fazem dois anos" -> "faz") and "haver" ("houveram muitas" -> "houve"), crase before a masculine word, pronoun or verb ("à partir" -> "a partir"); high confidence as `formal_error` (fixes applied only by PROOFREAD), suggestions in informal text, the author's choice in literature. Controls: clitic pronouns, invariable nouns, numerals, auxiliaries, "à mulher", "à vista", one-letter labels (DF-06). The planner now acts on these errors as point edits: before, a text whose only problem was a grammar error was `no_change` and the model was never called.
- Acronyms with inner letters ("Radio Detection And Ranging (RADAR)") are definitions (V09-GAP-11).
- **DOCX workflow** (`voznativa/docx.py`; `voznativa docx extract | apply | check`; `rewrite FILE.docx --docx-out NEW.docx`), standard library only (V09-GAP-13). A paragraph is editable only when its runs hold plain text with one formatting; hyperlinks, fields, tabs, breaks, images, notes, equations, text boxes, bookmarks, tracked changes, comments and mixed formatting protect it, with the reason. Edits go to a new file; only the XML of the edited paragraphs changes and every other part is copied byte for byte (no XML re-serialisation, which would rename namespace prefixes and break `mc:Ignorable`). `check` proves it part by part. On the first dogfood's real DOCX (private; counts only): a round trip without edits kept 27 of 27 parts byte-identical, and an edit on a copy passed `check` and opened in python-docx. Rendering in Word or LibreOffice was not tested.
- **Pack contract** (`voznativa/packs.py`, `voznativa packs list | validate`, V09-GAP-21): one envelope for every pack kind before the kind's own validator: safe id equal to the file name, size and string limits, `safe_load` only, short compilable regular expressions, paths kept inside the pack, and keys that would change a gate or run code (`severity`, `guards`, `compare`, `protect`, `exec`, `module`...) refused anywhere. External community packs load from `VOZNATIVA_PACKS_DIR` and need a licence and provenance; an invalid file refuses the folder (exit 64) and an external pack cannot replace a bundled one. Bundled packs gained `license` and `provenance` (content unchanged). Example: `examples/packs/pesquisa-ux.yml`. Docs: `docs/guide/PACKS.md`, `docs/policy/CONTRIBUTING_LINGUISTIC_DATA.md`. Corpus Registry: the 13 sources named in the round were re-verified live (`evals/corpus/runs/verify-2026-11-18.json`); no state changed.
- **PDF workflow** (`voznativa/pdf.py`; `voznativa pdf extract | annotate`; optional extra `voznativa[pdf]` = `pypdf`): text per page with end-of-line hyphenation joined only for words the document uses, ligatures normalised, equation and code lines replaced by protected placeholders; notes per page in a new PDF. No word boxes, no OCR, no editing of the PDF. Without `pypdf` the commands exit 69 with the install hint. The CI test job now installs the extra.

- **Evaluation of the round** (`docs/releases/v0.9/EVALUATION.md`): `scripts/v09_before_after.py` runs the engines of two checkouts on the same data (frozen regression 86/89 -> 88/89 detected with false alarms unchanged; v0.8 events development 14/15 -> 15/15, holdout false alarms 3/12 -> 2/12; unnecessary edit plans 2/49 in both); `scripts/v09_arms.py` compares a direct LLM call with the engine on the same model and texts (direct call changed 6 of 6 texts that needed no change, the engine 0 of 6; of the 5 compare signals on the direct call, a reading found 1 real change and 4 false alarms of `compare`); targeted mutation of the v0.9 safeguards, 20/20 killed after two missing controls were added. Other-vendor judge, blind human review and AI detectors: NOT_RUN.

### Fixed
- **V08-GAP-20:** an attribution in the passive with an agent ("os clientes foram informados pela gerente") is the same attribution as the active; without the agent it is still a lost source.
- "deixou de enviar" and "não envia mais" are the same negation (cessative "deixar/parar de" + infinitive counts as negation; "não deixe de" stays a fixed expression); "deixou de enviar" -> "envia" is a removed negation (critical). An aspectual auxiliary ("deixou de", "passou a") is no longer read as a lost action.
- A verb of the same event class is not `predicate_missing` ("solicitou" -> "pediu").
- **V09-GAP-10:** a text that uses three or more distinct technical terms is in the tech domain whatever its genre, so "backend", "branch", "deploy" are no longer suggested for replacement in an academic report on software (business jargon in academic text is still suggested).
- **V09-GAP-24: self-judgment accepted when the command lines differed.** The judge counted as independent (`generator_relation: unknown`) whenever its command line differed from the writer's in any argument, so the same model approved its own candidate (the first 0.8.1 dogfood accepted a unit that a human review rejected). The relation now also uses the declared model (`--model`/`-m`, including behind a wrapper) and the agent CLI: same model, or the same agent CLI without evidence of a different model, is `same_agent` (no approval); two declared, different models are `different_model`. Reproduced and fixed with real `claude -p` calls (0.8.1: `accepted_by_llm`; now `needs_judgment`). **Behaviour change:** `claude -p` as writer and `claude -p` as judge no longer accept a rewrite; use a judge with a different declared model, or a signed human review.

### Changed
- `evals/test_v08_compare_perf.py` measures process CPU time over three interleaved repeats (minimum of each size) instead of wall time over two sequential runs; the x19 threshold is unchanged (V09-GAP-14).
- `rewrite` options `--attempts`, `--candidates`, `--timeout`, `--provider-env`, `--judge-votes`, `--long-form`, `--segment-words` and `--max-calls` now default to "not given" in the parser and take their documented defaults from the configuration layer; with no configuration file the values are the same as in 0.8.1.

### Documentation
- README: long-form rewriting is no longer described as "only tested with a stub" (two dogfoods ran it with a real provider); test counts point to the 0.8.1 qualification. `LICENSING.md` no longer opens by saying the repository has no licence (MIT since 0.6.0). The two dogfood records say that their branches were later integrated and released as 0.8.1.
- Install guide: installation from a tag and from the release wheel with checksum; troubleshooting for `Cannot import build backend 'setuptools.build_meta'`, found while verifying the tag install on a machine with `PIP_NO_BUILD_ISOLATION=0` (pip reads that `0` as *isolation off*).

## 0.8.1 — 2026-11-16 (GitHub release; not on PyPI)

Patch release: nine defects (DF-01 to DF-09) found by two agent-led dogfoods with real long academic documents and a real provider. The documents and every prompt stay outside the repository; every regression test uses synthetic fixtures written in another domain, and each one fails on the code before its fix and passes after (controls pass on both). Records: `docs/releases/v0.8/DOGFOOD_TG1.md`, `docs/releases/v0.8/DOGFOOD_TCC2.md`; qualification: `docs/releases/v0.8.1/RELEASE_QUALIFICATION.md`.

**What passing tests mean.** They show that the listed defects are fixed and that the frozen suites did not regress. They do not prove semantic equivalence of any rewrite: apart from identity, no deterministic check can, and the engine still asks for a judgment or a human review. In both dogfoods a human review rejected candidates that the gates and a same-model judge had let through.

First dogfood: a technical report (about 7,300 words) converted from DOCX outside the product. Regression tests: `evals/test_v081_dogfood.py` (DF-01 to DF-03), `evals/test_v081_compare_omission.py` (DF-04) and `evals/test_v081_marker_forms.py` (DF-05).

### Fixed
- **DF-01: `--max-calls` did not bound the judge.** In long form only the writer spent `Limits.max_provider_calls`; every judge vote was a provider call outside the budget (real run: 12 counted, 16 made). The judge now spends the same budget; a vote refused by the budget leaves the unit unjudged, never accepted. The record has `provider_calls` (writer and judge) and a new `judge_calls`.
- **DF-02: a self-judged long document was accepted.** `rewrite_document` passed the writer to `rewrite` inside its budget wrapper, so a judge that was the writer itself was no longer recognised as `same_agent` (V08-GAP-16) and its own "equivalent" accepted every unit; the one-unit path already gave `needs_judgment`. `_generator_relation` now looks through the wrappers.
- **DF-03: one term spelled two ways after a long-form rewrite.** Units are rewritten separately; a respelling suggested by the anglicism finding ("backend" -> "back-end") reached some units only. The document guards now report `term_variant` (a hyphenated form and its unhyphenated twin both present when the original had one of them), and the outcome is at least `needs_review`.
- **DF-04: a dropped clause could be a false green.** `compare` checked omissions per sentence against the stems of the whole candidate (additions were also checked per clause). Deleting a trailing clause with a concrete result (synthetic case: ", gerando planilhas auditáveis dos lotes") gave `no_deterministic_issues`. A clause whose content words are absent from its aligned candidate sentence and both neighbours is now `possible_omission` (major), with the thresholds already used for an inserted clause. A clause that is wholly an editorial formula or connective of the pattern catalogue ("No cenário atual", "Dessa forma") is not a claim; replaying the real run's recorded answers through the fix found the connective case before release.
- **DF-05: gerund and phrase forms missing from the marker lexicons.** The causal list had "gera", "gerou", "causa", "leva a" but not "gerando", "causando", "levando a", and had "por isso" without "por essa razão"; the evidential list had "indica" without "indicando". Rewrites the planner itself asks for (", gerando X" -> " e gerou X"; ", indicando X" -> ", o que indica X") changed the counts and were flagged, two of them as critical in the real run, so good candidates were discarded; and deleting a causal gerund clause changed no count at all. Added: `gerando`, `causando`, `provocando`, `levando a`, `resultando em`, `fazendo com que`, `por essa razão`, `por esse motivo` (causal); `indicando`, `sugerindo`, `apontando para` (evidential). Semantic suites, holdouts, predicate sample (17/20, 1/18) and benches (22/22, 36/36) unchanged.

Second dogfood: a long academic report available only as PDF, converted outside the product. Tests: `evals/test_v081_diagnose_labels.py`, `evals/test_v081_entity_in_token.py`, `evals/test_v081_moved_groups.py`.

- **DF-06: `--mode PROOFREAD` deleted a conjunction after a one-letter label.** `repeated_word` read "os lotes C, E e G" and "o lote A a ser enviado" as repetitions with `auto_fix`, and PROOFREAD removed the "e"/"a" (reproduced on the CLI). A one-letter pair in different case is no longer a repetition; "o o" and "e e" are still fixed.
- **DF-07: false `acronym_redefined` contradictions.** The six words before the parenthesis were compared, so the same expansion with a different lead ("Implantação do Sistema de Gestão de Estoques (SGE)") and a parenthesis that does not spell an acronym ("Rotina de cálculo de frete (SQL)") were reported as contradictions (4 false majors on the real document, all from headings). The expansion is now the shortest run of trailing words whose initials cover the acronym's letters; with none, there is no definition. Known gap: acronyms built from inner letters (e.g. RADAR, from "Radio Detection And Ranging") are no longer checked.
- **DF-08: no long-form rewrite could survive an entity found inside a token.** Flattened math from a PDF ("C ∈Rm×n") gives the entity "×n", which the whole-word presence check never finds: every edit anywhere was `span_missing` (critical), and the global validation reverted 13 of 13 changed units. The same extraction on the other text now also counts as presence.
- **DF-09: a split sentence and a trailing citation far apart were a "moved" marker.** `*_moved` compared aligned pairs one by one; a citation after the period (". [17].") is a sentence aligned by its number to the merged candidate sentence, and a split leaves the aligned half without the marker. Sentences without content words are now left out of the move count, and a new unaligned candidate sentence counts with its neighbour's first pair. Real distant and neighbouring negation moves stay critical.

### Known limitations (not fixed in 0.8.1)
- Units of a long document are rewritten separately and can converge on one new construction ("Essa X permite…" went from 3 to 11 while pattern findings fell from 37 to 8); no detector sees it.
- A removed content qualifier ("envio automático" -> "envio") is `no_deterministic_issues`; grammar errors (agreement, government) are not findings, so a unit without findings never reaches the model.
- DF-07 abstains on acronyms built from inner letters.
- VozNativa does not read DOCX or PDF; both dogfoods converted documents with their own tools.
- `evals/test_v08_compare_perf.py` is timing-sensitive: under full-suite load on the development machine its 8x growth ratio crossed the 19x bound (19.4, 21.2); measured alone it is about 12-13x on both 0.8.0.dev0 and 0.8.1.
- Independent holdout and blind human review are still NOT_RUN (they need other people).

## 0.8.0.dev0 — 2026-11-08 (GitHub pre-release; not on PyPI)

Development version published only as a GitHub pre-release (not stable, not on PyPI). Plan: `docs/releases/v0.8/PLAN.md`; state: `docs/releases/v0.8/EXECUTION_STATE.md`; gaps: `docs/releases/v0.8/GAP_REGISTER.md`.

### Fixed
- **Document plans could authorise themselves to rewrite verse (V08-GAP-01).** `validate_plan` read `verse_explicit` from the serialised plan, so a plan edited to say `true` (with its policy and unit actions edited to match) passed validation and let `reassemble` replace a poem. The authorisation now comes from the caller: `validate_plan(plan, text, verse_explicit=False)` and `reassemble(text, plan, replacements, verse_explicit=False)`; the plan's field must agree with the caller and grants nothing by itself. A non-boolean grant raises `TypeError`. **API change:** code that reassembles a plan built with `verse_explicit=True` must now pass `verse_explicit=True` to `reassemble`/`validate_plan`. `rewrite_document` and the CLI already pass the caller's flag.
- **`rewrite_document(resume=...)` trusted earlier records (V08-GAP-09).** A forged record with `outcome: accepted` made the whole document `accepted` with no provider call and no judge; a forged candidate could change a unit's block structure; a record without `action` crashed with `KeyError`. Now only the candidate text is reused: the record is rebuilt from the plan, the candidate must keep the unit's structure and pass the unit gates again, and the outcome is the more cautious of the gates and the earlier claim, so a judge's verdict is not inherited.

### Security (CP13)
- Threat model (`docs/releases/v0.8/THREAT_MODEL.md`): trust boundaries, and per threat the control, the test that proves it and the residual risk.
- A standards file with invalid YAML or a Python tag is refused with a clear error and nothing is constructed (was a raw `yaml` exception).
- `voznativa compare` refuses inputs above 200,000 words (exit 64) instead of running for many minutes.
- Tested: offline commands open no network connection; a forged fence-closing tag in the text stays inside its block. The provider still inherits the environment by default (`--provider-env minimal` is the safe option); recorded as an accepted risk.

### Documentation (CP12)
- User guides in `docs/guide/`: INSTALL (Windows, Linux, macOS; pipx/uv documented, not verified), QUICKSTART (every annotated command is run by a test with its exit code), CLI (generated from the parser by `scripts/cli_reference.py`, drift-tested), AGENT_SKILL (the three modes, installation per host with verification state), TROUBLESHOOTING.
- `docs/README.md` is a hub by audience linking every document with its state; `docs/releases/v0.8/DOCS_INVENTORY.md` classifies all 62 documents with their measured dependants (`scripts/doc_inventory.py`); historical and superseded documents carry a status banner.
- **Documents moved into folders** at the maintainer's request: `docs/guide`, `architecture` (+ `adr`), `evidence`, `policy`, `evaluation`, `engineering`, `research`, `releases/v0.3`..`v0.8`; file names unchanged. Every mutable reference was updated (links recomputed, tests, `ci_evidence.EVIDENCE_PATHS`, `validate_package.py`, code, data, `LICENSE`, `pyproject.toml`); immutable evidence records keep the old paths, resolved by `docs/PATH_MAP.md`.
- `validate_package.py` now checks every documentation file for broken relative links, missing anchors, personal absolute paths (code blocks included), secret-looking tokens and, in current documents, subcommands that do not exist; `test_v08_doc_validator` plants each defect.
- V08-GAP-11: the v0.8 state and qualification records are in the CI evidence allowlist before the final run.

### Standards (CP10-CP11)
- `voznativa standards list | resolve` and `voznativa/standards.py`: a registry of editais, manuals, norms and exam guides (one YAML per source, strict validation, verification ladder CATALOGUED -> SOURCE_CITED -> VERIFIED) and an Applicability Resolver that picks the edition valid on the document's submission date, never the latest by default; two valid editions of one series are CONFLICTED for a person.
- Optional `document_profile` in the Context Contract (`route --document-profile`); without it the contract is unchanged.
- `voznativa rubric` (`voznativa/rubric.py`): objective criteria checked only where the source applies and the criterion is at least SOURCE_CITED; subjective criteria listed as NEEDS_JUDGMENT; no score, total or invented weight.
- Enem pilot with real sources: the 2026 essay guide is SOURCE_CITED from the official gov.br page (the PDF could not be downloaded from this machine, so no hash and no criterion read from the file); the 2025 guide is only CATALOGUED. The academic pilot is NOT_RUN (no institutional source verified). `docs/releases/v0.8/DOCUMENT_STANDARDS.md`.

### Agent Skill (CP9)
- Agent-led pilot: this development session acted as the Skill's host agent on three authored texts, following `SKILL.md` as written (18 CLI runs, AGENT_OBSERVED; no API or paid service). It exercised NO_CHANGE, an edit, a rejected candidate corrected as the Skill instructs, and self-assessments recorded without acceptance. `evals/v08/agent-pilot/PILOT.md`.
- Fixed (V08-GAP-17, found by the pilot): the default flow decided NO_CHANGE from `patterns` alone, so a repeated word and a weekday/date contradiction (seen only by `diagnose`) went unreported. Step 1 now runs `diagnose` too: a formal `auto_fix` error is edited alone (`--mode PROOFREAD`), contradictions and ambiguities go to the user as suggestions.

### Fixed (V08-GAP-16)
- A host agent judging its own candidate was recorded as `accepted_by_llm`, like an independent model. Judgments now carry `generator_relation` (`same_agent`, `different_model`, `unknown`); `same_agent` + equivalent is kept as `agent_assessment` (AGENT_OBSERVED) and accepts nothing, the report requiring an independent judgment; a self-rejection still fails. The engine sets the relation itself (`same_agent` when the judge is the generator object or command line, otherwise `unknown`). `SKILL.md` tells the agent to declare it.

### Evaluation (CP8)
- `voznativa/axes.py`: per-candidate quality axes (editorial formulas, unnecessary change against the plan, slang and epoch terms, regional forms, genre drift, voice distance) built from the engine's detectors and labelled as deterministic proxies; `not_applicable` instead of a pass when there is nothing to measure. Not a quality score.
- Router audit reproduced on a fresh machine with the same result as v0.7 (precision 93.8%, useful coverage 8.8%, wrong 0.58% over 7,424 windows). A threshold curve (`scripts/experiments/v08_router_curve.py`, replaying the router's own rule) shows the current thresholds at the knee; low coverage comes from missing cues for news and blogs, not from thresholds. No threshold changed. `docs/releases/v0.8/EVAL_MATRIX.md`.

### Performance (V08-GAP-12)
- `compare` on long documents: sentence alignment uses an inverted index and a shortcut for identical stem sets; entity-name lookups use a word index confirmed by the same regex, falling back to the full scan for characters with irregular case-insensitive matching. Output identical (0 of 309 suite reports changed; reference scans kept and tested). Well-formed 30k-word document 24.7 s -> 8.5 s. Residual: each protected value is still searched in the whole text.
- `rewrite_document`: the document time limit now covers the global validation, where each revert re-runs `compare`; out of time, the original is returned.

### Fixed (V08-GAP-13)
- False red on long documents: appending one sentence to a 17k-word document gave `fail` (`negation_moved`, `modality_moved`). Cause: sentence alignment broke ties by taking the first candidate, and two sentences that differ only by "não" have the same content stems, so in a document quoting both the negated one aligned to the positive one. Ties now go to the nearest position; a higher similarity still always wins. 0 of 309 suite reports changed; well-formed documents are clean up to 30k words; negation and modality guards still fail on real changes, including inside the twins. Side effect: swapping two such twins, silent before (a false green), now fails. Preferring an identical surface text was tried and rejected (an unchanged copy elsewhere hid a negation removed from the other). `evals/test_v08_alignment.py`.

### Semantics (V08-GAP-04)
- `compare` reads minimal event frames (`voznativa/events.py`): `recipient_dropped` / `recipient_changed` (a transfer verb's recipient is gone or another), `agent_recipient_swapped` (giver and receiver exchanged), `event_converted` (the verb became its converse with the same subject; with the roles swapped it is the same event and nothing is flagged). All major, never critical; frames abstain on time, purpose, fixed phrases and the object's article. Verb classes: `voznativa/data/verb_relations.json` (authored, E0).
- New antonym classes for the existing critical `polarity_flipped`: hire/fire, export/import, switch on/off, and finite forms of deferir/indeferir; explicit forms where a prefix would catch other words (contrato, importante).
- Measured on sets frozen before the code (same author, not independent): development 7/15 -> 14/15 risks flagged with false alarms unchanged at 2/13; prospective holdout, run once, 5/12 -> 11/12 with false alarms unchanged at 3/12; predicate sample 16/20 -> 17/20. Frozen suites and benchmarks unchanged. Still invisible: a different event with no lexical relation (assinou -> recebeu). `docs/releases/v0.8/SEMANTICS.md`.

### Performance
- `spans.extract` is no longer quadratic (V08-GAP-02): 40k words 18.6 s -> 1.6 s, 80k 30.1 s -> 3.0 s on the same machine; `build_plan` on 40k words 9.1 s -> 0.73 s. Output is byte-identical on 3,036 texts and on the 40k/80k digests. `compare` is still quadratic on long documents (V08-GAP-12, open). Measurements: `docs/releases/v0.8/PERFORMANCE.md`.
- `morph.analyse_word` is memoised (each call still returns new dicts).

### Fixed (determinism)
- The order of `morph.analyse_word` results depended on `PYTHONHASHSEED`; ties between endings of equal length are now ordered. Contents and every `compare` report are unchanged.

### Added
- `voznativa doctor`: installation check (Python, PyYAML, references, package data, temp dir, whether known provider variables are set, never their values); no network, reads no text; exit 1 only when something will not work.
- `voznativa evaluate` (Evaluation Core, `voznativa/evaluation.py`): a dataset spec reads the existing suites in place through adapters, each source with an explicit split that must agree with its MANIFEST (a developer-written suite cannot be an independent holdout; a changed frozen file makes the run INVALID). Axes `semantic_risk`, `status_agreement` and `decision` are reported separately and per split, with denominators and Wilson intervals; the run record keeps revision, versions, input hashes, per-case results without the texts and a results digest; `--verify` detects an edited record. Arms that need a model or people are listed as NOT_RUN. Protocol: `docs/releases/v0.8/EVAL_PROTOCOL.md`.
- `voznativa evaluate --replay RUN`: re-executes a recorded run with the code and inputs of its revision (`git archive`, inputs checked by hash) and compares the digest: REPRODUCED, DIFFERENT or NOT_REPLAYABLE. `--verify` now states that it checks internal consistency only: `results_sha256` is not a signature, and a forger who recomputes it passes `--verify` but not `--replay` (tested).
- Independent splits need `independence_evidence` (author, custodian, the freezing commit holding the file with the MANIFEST hash, an attestation file); a bare `independent: true` makes the run INVALID. Paths that resolve outside the repository through a link or junction are refused.
- Leakage between sources (exact after folding, or word-trigram Jaccard >= 0.8) is reported per run; a text shared with a holdout makes the run INVALID. Repository audit (`scripts/experiments/v08_leakage_audit.py`): developer holdout case `ho-022` is a copy of development case `rel-agent-001`; one `ptbr-bench-v5` case repeats a development text committed before the benchmark was frozen, so 1 of its 36 "out of distribution" cases is not (the README says so). Frozen files unchanged.
- Benchmark arms B0-B6 behind one interface (`voznativa/arms.py`): B0 and B2 run offline; arms that need a provider are NOT_RUN without one; a test stub yields `SYNTHETIC_FIXTURE`. `engine.skill_prompt` is the prompt `rewrite-prompt` prints (moved out of the CLI, output byte-identical), so arm B3 sends exactly what the Agent Skill gives the host agent.
- `voznativa demo`: the quickstart offline on bundled texts (identical to `examples/quickstart/`, kept so by a test); no model, no key, no file written; `--json` for the structured result.

### Changed
- Expected input errors now say what to do, in Portuguese, with the same exit code 64: file not found (with the working directory), not UTF-8 (with the byte position), a directory instead of a file. `rewrite` without a provider points to `voznativa demo`.

### Assurance
- The local package gate (`qualify` `package:sdist-wheel-smoke`) now runs the **whole unittest suite against the installed wheel** (V08-GAP-06): the tracked tree without `voznativa/` and the packaging files, so fixtures exist but the code can only come from the wheel; the import origin is checked first. Local run: 748 tests, 746 PASS, 2 skips with stated reasons. The CI package job still runs the installed-wheel smoke only (this entry said otherwise until CP16; corrected). `test_regional` reads its pack through the imported package; the `bench_v3` end-to-end test skips when the engine is not this checkout's (its own guard).

### Dogfood (CP14-CP15)
- Assertiva (agent-led): 13 false-green leads judged by negative controls; 11 tests that passed while the code produced nothing were fixed (V08-GAP-26). Cosmic Ray on `events.py` found that a singular passive ("foi enviado à diretoria") had no event frame, so a dropped or swapped recipient there went unreported; fixed (V08-GAP-27). Two patches for Assertiva are kept as files in `docs/releases/v0.8/upstream/` (not pushed).
- Derivanta Engine (agent-led): declared vocabularies (`standards.DECISIONS`, `evaluation.AXES`) are now tested against what the code emits; one owner for the plan fields of a `rewrite_document` record; the v0.8 traceability matrix covers every v0.8 test file. The Engine's unhelpful error for an invalid traceability input (DEF-VN-08) was fixed on its PR #3 branch.
- Recorded tool outputs under `evals/assurance/runs/` are evidence, not cases: the validator and a test no longer read a Cosmic Ray dump as a case file (the CP14 evidence commit had broken the gate).

### Known
- Semantic quality is not independently validated: no independent holdout, no blind human review, no real-provider runs (CP9 R1-R4 NOT_RUN, awaiting authorization). Every measured set was written by the developer side.
- A different event with no lexical relation ("assinou" -> "recebeu") is only informational (`predicate_replaced`); the irregular participle "entregue" and a second coordinated participle get no event frame (V08-GAP-04, -27).
- The Enem 2026 guide is SOURCE_CITED without a file hash (V08-GAP-21); no academic standards source is verified (V08-GAP-22).
- `compare` is still slower than linear on very long documents (V08-GAP-12, partial); two old import cycles remain (V08-GAP-28).

## Unreleased (0.7.0.dev1)

Stabilization of 0.7.0.dev0, **not a release and not qualified externally**. Plan and findings: `docs/releases/v0.7/PLAN_v0.7.0.dev1.md`; state: `docs/releases/v0.7/V07_EXECUTION_STATE.md` (section v0.7.0.dev1).

### Fixed
- `compare` false green: an action or commitment replaced by a light verb ("será enviado" -> "vai até") kept values and negation and passed as `no_deterministic_issues`. New `predicate_missing` (major, review) and `predicate_replaced` (info) from rule-based verb anchors; experimental, measured only on a non-independent sample (`evals/predicates/`).
- `tense_changed` read periphrastic and synthetic future ("vai depositar" / "depositará") as different tenses.
- Slang lexicon validation: attestation `count`/`words` must be integers >= 0, years integers with `from <= to`, `last_verified_at` an ISO date, `schema_version` an int. A string count used to crash with `TypeError`.
- README: the first-use example lost the action and was presented as the good candidate; the claim that the gates "prove" preservation is gone. The quickstart now shows a kept action, a removed negation and a lost action.
- Document plans (`document.validate_plan` / `reassemble`): a serialised plan whose unit `action` was flipped from `protect` to `rewrite` (or whose `kinds`, `blocks` or core offsets were edited, even with recomputed hashes) let `reassemble` replace a code block, table, separator or quotation. Protection is now derived again from the text and the policy; unit indices, block coverage, kinds and core offsets must match; replacements for unknown units or non-text replacements are refused. `rewrite_document` builds its own plan, so this affected the public plan API, not the CLI flow.
- A whitespace-only document crashed `build_plan`/`rewrite_document` with `AssertionError`; it is now returned unchanged (`no_change`).

### Assurance
- CI evidence (`scripts/ci_evidence.py`): after a green run, only non-executable records (`.json`, `.jsonl`, `.md`, `.txt`) under `evals/assurance/runs/` keep code equivalence; a harness `.py`, `conftest.py` or `pyproject.toml` there now invalidates it. The diff runs with `--no-renames`, so code moved into an evidence folder still shows the path it left. A qualifying run must be `workflow_dispatch` and carry exactly the jobs the workflow declares, matched by name (a duplicate can no longer hide a missing combination).
- Boundary oracles for `document.py` (segment cut, back-off, forced cut, core trimming, field-by-field refusal); replay of the 52 sampled survivors of CP5 round D.
- Mutation round C of `compare.py` complete (rows 76 and 429-583, 271 of 271: 201 killed, 70 survived; no mutant killed in CP5 survives now). Oracles for the sentence-level checks (`evals/test_compare_signal_oracles.py`): where a moved marker left and landed, the alignment threshold, and the abstentions of the tense and predicate checks; 44 of the 70 survivors killed by that file alone, 22 argued equivalent, 4 in backlog B-M2.
- Mutation triage of `temporal.py`: 5 of the 12 `==` -> `is` survivors called CPython-equivalent were test gaps (YAML, regex and CLI values are equal but not identical); now killed. Errata in the v0.7 `MUTATION.md`.
- Validator refuses a Markdown table row split across lines (two register rows were corrupted by a heredoc).

## Unreleased (0.7.0.dev0)

Development version, **not a release and not qualified externally** (no PyPI, no tag). Round state: `docs/releases/v0.7/V07_EXECUTION_STATE.md`; qualification: `docs/releases/v0.7/V07_RELEASE_QUALIFICATION.md`.

### Fixed (known gaps of 0.6)
- **G1** router: hard-wrapped literature with `--` dialogue was routed as WhatsApp. Inference runs on an unwrapped copy, `--` dialogue is a literary cue, chat needs two cue families; `unknown` with literary or historical evidence keeps the literary limits (`router.py`, `evals/test_router_v3.py`, 14 frozen oracles).
- **G2** dedup: a chapter inside its novel did not cluster. Directional containment over an inverted shingle index (`processing.containment_links`, `evals/test_containment.py`); 52 contained pairs crossed the earlier calibration/evaluation split.
- **G3** slang: "de boa" followed by a word was missed. Sense per occurrence by the class of the next word; old senses in pre-reform text and ambiguous forms without informal evidence are not counted (`temporal.observe`, `evals/test_slang_v07.py`).
- **G4** engine: no segmented rewrite. `engine.rewrite_document` and `rewrite --long-form` (`evals/test_document_rewrite.py`).
- `compare` false greens: a negation moved between sentences, a dependent paragraph moved, a short added sentence, a dropped negation in a rephrased sentence (`evals/test_global_guards.py`).
- CRLF text routed as `unknown` and seen as one paragraph; `--cmd` with a quoted Windows path failed; pre-reform Brazilian spelling read as PT-PT; "propina" alone read as PT-PT.

### Added
- Context Contract v3 (14 dimensions with value, source, confidence; `protections`).
- Document contract (`voznativa/document.py`): lossless units, protected blocks, inventory, carry, dependencies, limits.
- Verb morphology with abstention (`voznativa/morph.py`) and the `tense_changed` review signal; ADR-0002.
- Original-error awareness and editorial modes (`voznativa/diagnose.py`, `voznativa diagnose`, `rewrite --mode`).
- Character integrity audit and provenance record (`voznativa/integrity.py`, `voznativa integrity`, `provenance` in every rewrite result).
- Corpus: safe TEI/XML reader, per-document licences, `text_rights: unclear`, CC 3.0 licences, CoNLL-U documents; four UD treebanks integrated (GSD, PetroGold, PUD, DANTEStocks): 3 -> 7 sources in evaluation; cross-genre evaluator.
- `ptbr-bench-v5` (out-of-distribution conformance, frozen before its first run).
- External detector benchmark tooling (`evals/external_detection/`): adapters and the H0/H1/A0/A1 protocol; live runs NOT_RUN.
- Assurance: `scripts/checkpoint.py` (exit codes kept, push verified on the remote), `scripts/ci_evidence.py` (CI evidence verified live by SHA), gate `ci:workflow-triggers`.
- README rewritten as product and engineering entry point, checked by `evals/test_readme.py`; `examples/quickstart/`.

### Not done
- Model arms of the benchmarks, human reviews, independent holdout, live detector runs: NOT_RUN.
- Pronoun/coreference, agreement and government checks, narrative model: backlog (`docs/releases/v0.7/V07_LINGUISTICS.md`).
- Standards/rubrics line: vision and ADR only (`docs/architecture/V08_STANDARDS_VISION.md`).

## 0.6.0.dev0

Development version, **not a release and not qualified**. Inventory and gaps: `docs/releases/v0.6/AS_IS_v0.6.0.md`. Original VozNativa material is now MIT (`LICENSE`, `docs/policy/LICENSING.md`). CI runs only by manual dispatch.

### Added
- **Corpus platform** (`voznativa/corpus/`):
  - **Registry** of 33 sources. Each status is a claim backed by a recorded verification: CATALOGUED, SOURCE_VERIFIED, ACCESS_VERIFIED, CONNECTOR_READY, LOCALLY_VALIDATED, EVALUATION_INTEGRATED.
  - **Data policy** that decides each of 12 operations from the identified licence, personal data and documented permissions, and fails closed.
  - **Bounded connectors:** host allowlist, Range prefixes, sha256, a cache outside the repo, and a decompression-bomb and path guard.
  - **Provenance:** a hash of the original and of the normalized text, MinHash near-duplicates and splits that never cut a group or a duplicate cluster, plus a leakage check.
  - **CLI:** `voznativa corpus list|info|permissions|validate|sample|prepare|evaluate|report`. Exit 77 when the policy refuses.
- **Sources read end to end:**
  - UD Portuguese-Bosque;
  - an 8 MB prefix of B2W-Reviews01;
  - a 6 MB prefix of a CC0 Machado de Assis corpus.

  All three are EVALUATION_INTEGRATED. Only aggregate counts are committed.
- **Calibration against human text** (`evals/corpus/CALIBRATION_v0.6.md`):
  - PT-PT markers: 0 false positives in 4,207 Brazilian sentences; recall 12% per sentence and 41–44% per document;
  - edit rate on published human text: 0.2–0.3%;
  - `dc-029` stays INCONCLUSIVE, and no threshold was changed.
- **Temporal slang** (`voznativa/temporal.py`, lexicon v2, `scripts/slang_attest.py`):
  - 30 entries, attested in dated corpora;
  - 4 reach E2 (2018 reviews), and none is attested after 2018;
  - epoch parsing and epoch notes;
  - generation is off;
  - an agent sense check, not a human one, is in `evals/corpus/SLANG_SENSE_CHECK.md`.
- **Community packs v2** (`voznativa/community.py`): a taxonomy and behaviours; 4 draft packs that preserve terms and never add them.
- **Shared stuffing guard** (`voznativa/stuffing.py`), reused by the regional guard.
- **Integration with explicit precedence:**
  - router `--epoch`;
  - Voice Contract temporal and community decisions;
  - planner sections and prompt lines;
  - engine review codes `slang_introduced`, `slang_stuffing`, `author_slang_removed` and `community_term_introduced`;
  - profile habits `slang.*`;
  - community context withdraws anglicism findings on preserved terms.
- **Long texts** (`voznativa/longform.py`):
  - a dependency map and lossless segmentation that reports every forced cut;
  - a literary policy: no rewrite of verse without an explicit request, and local edits only for literary prose.

  Evaluation on Machado de Assis is in `evals/corpus/LONGFORM_v0.6.md`. The engine does not yet rewrite by segments.
- **`ptbr-bench-v4`:** 22 cases frozen before any run. The deterministic arm scores 21/22. The model arms are NOT_RUN, and `ptbr-bench-v3` is unchanged and NOT_RUN.
- **Known gaps as expected-failure tests** (`evals/test_known_gaps_v06.py`):
  - router misreads wrapped literary dialogue;
  - chapter-in-novel containment is not detected;
  - the "de boa" recall limit.

### Fixed (each with a test)
- **Windows provider timeout:** orphaned grandchildren survived. A Job Object is now created before the process starts, which fixes the flaky CI #122.
- **CI evidence** is bound to the exact SHA, and is NOT_RUN on a dirty tree or without a green run of HEAD.
- **Literary text:**
  - Pre-1943 Brazilian spelling and characters' forms of address made 55% (Gutenberg) and 16% (Wikisource) of Machado's literary segments plan an edit.
  - In the literary genre, the PT-PT variant is now a note that never decides or gets acted on, and mixed forms of address are not a finding.
  - The note-only part was found by `ptbr-bench-v4`, in case `bv4-lt-03`.
- **Installed packages refused the corpus registry,** because evidence files exist only in the repository. This broke the installed smoke from `9f65145` to `43c2df8`, and the package gate was not run at those checkpoints.
- **`corpus_verify --only` overwrote the full verification record** of the same day. It was restored from git. No corpus run can replace another run's file now.
- **Long-text classifier:**
  - the case-insensitive heading regex;
  - paragraph openings that were always empty;
  - hard-wrapped prose read as verse;
  - "--" dialogue that was missed.
- `corpus info <unknown>` raised KeyError; it is now exit 64.

### Assurance (CP12)
- **Derivanta Engine** 0.1.0@17fa564: 98 INFO findings, all complexity or duplication candidates. One was acted on: the evidence ladder now has one owner.
- **Cosmic Ray** at `f5f2d30`, before the CP12 tests:
  - `stuffing.py`: 32 of 72 mutants survived;
  - `temporal.py`: 264 of 701 survived, most of them equivalent annotation mutants.

  Targeted tests were added; before/after numbers are in `evals/assurance/runs/2026-11-05-v06-cp12/`.

## 0.5.0.dev0 (development; continued as 0.6.0.dev0, never released)

Development version, **not a release and not qualified**. Plan and status: `docs/releases/v0.5/PLAN_v0.5.0.md`. Builds on the hardened v0.4.0 (`v0.4.0-dev` at `8a530f8`). The external criteria inherited from v0.3.0 (independent holdout, blind human review, CI) are still open.

### Fixed (v0.4.0 hardening; each has a regression test)
- Usage errors (unknown flag, missing argument) exited 2, the same code `compare` uses for `review_required`; every command now exits 64 (found by the new qualification runner).
- A frozen holdout could be edited with the test green if the manifest's `frozen` key was renamed (false green confirmed with a negative control after an Assertiva lead); the set of frozen suites is now pinned and the decision and benchmark cases are hash-checked too.
- Benchmark scoring counted a `provider_error` (original returned) as preserved invariants; rows are now classified on separate axes and the official `ptbr-bench-v2` run is rescored without being changed (v0.4.0: 14/14 invariants where an output exists and 1 system failure, not 15/15).
- Semantic Ledger: a bare weekday in a temporal slot ("começo segunda") was not a span (false red in `bv2-li-02` and a false green "segunda" → "terça"); "2 da tarde" did not equal "14h"; multiplier verbs ("triplicar a receita") were not values (`ho-007` now passes strictly; the frozen case is unchanged); role and order swaps between common nouns ("o cliente processou a empresa" reversed), also when the rewrite drops a formula, now need review (`role_or_order_swapped`).
- Decomposed accents (NFD) split "não" into "na" + "o" and changed 20 of 216 suite verdicts, some into false greens; a no-break space hid "fim do mês". Analysis runs on a canonical copy (NFC, plain spaces, no zero-width); the user's text is returned as given.
- An article contraction in a marker's first slot made "na função de gerente" causal and "pela conta de luz" a cause.
- The HMAC review key was written readable by other users and chmod-ed afterwards; it is created 0600 in one call.
- The installed-wheel smoke hid its real error behind a Windows `PermissionError`.
- The reviewer registry's relationship values were never validated; dead code and a duplicated command list removed.

### Performance
- `signals.markers` tries a phrase only where its first token occurs: `compare` on 8,000 words 10.4 s → 0.96 s; the comma-flood input 9.7 s → 0.10 s (identical markers, differential test).
- Plan adherence prunes sentence matching by difflib upper bounds: a model-free rewrite of 2,000 words 48.6 s → 1.1 s (same values). Ledger caching measured and rejected.

### Added
- `scripts/qualify.py`: single local qualification runner; each gate in its own process with its exit code; PASS / FAIL / BLOCKED / NOT_RUN / SKIPPED / INCONCLUSIVE / WAIVED_BY_OWNER; reproduces the CI package job; known failures and external evidence declared in `evals/qualification/`.
- Regional Evidence Packs (`voznativa/regional.py`, `voznativa/data/regional_packs/`, `docs/evidence/REGIONAL_EVIDENCE.md`, ADR-0001): versioned, validated contract; abstention by default; the author's observed form wins; pilot `br-norte-lex-mandioca` from published ALiB findings (counts and citations only). Wired into the Voice Contract, Voice Profile (`regional_form.*` counts), planner, `compare` (`regional_referent_changed`), engine (`regional_form_introduced`) and `voznativa regional packs|check`.
- Benchmark outcome axes (`voznativa.benchmark.outcome_axes`) with Wilson intervals; `ptbr-bench-v3` cases and manifest frozen (NOT_RUN) and its runner, with a fake-model harness test.
- Metamorphic tests of the gate (`evals/test_metamorphic.py`); H4 ledger probe; three targeted mutation runs recorded.
- Assurance records under `evals/assurance/` (Derivanta Engine and Assertiva runs, negative controls, dogfood ledger) and `scripts/assurance_record.py` (sanitized outputs with hashes).
- `examples/v0.5.0-demo.md` (`scripts/demo_v05.py`, no model): plan, review, returned original, planted instruction, regional abstention and option, provider outage.

## 0.4.0.dev0 (development; continued as 0.5.0.dev0, never released)

Development version, **not a release and not qualified**. Plan and status: `docs/releases/v0.4/PLAN_v0.4.0.md`. The v0.3.0 external criteria (independent holdout, blind human review round, CI) are still open and are not closed by anything below.

### Fixed (v0.3.0 audit gaps; each has a regression test)
- Eval reports mixed a missed detection with a different issue code: `ho-007` (frozen) is caught as `possible_addition` but asks for `span_added`. The strict count stays 23/24; reports now add `status_passed` and `failure_kind` (`false_green`, `false_red`, `severity_divergence`, `classification_divergence`). The case is unchanged.
- Create mode judged the output against the user's request only. The writer and a new grounding judge get the same labeled sources (fact files, repository docs, the request); a `supported` claim must quote evidence found in them. Values stated in the request count as sourced; `[DADO NECESSÁRIO]` gaps need review. `judge-prompt --fact/--repo` and `ground --request/--judgment` for skill mode.
- NO_CHANGE ignored an explicit change of destination: an e-mail asked for as WhatsApp came back untouched, and a model NO_CHANGE was accepted even then. Requested targets (genre or channel confidently different, register, audience, voice, region/community) now reach the prompt; a model NO_CHANGE on a changed destination is retried once and then sent to review; results name the NO_CHANGE kind.
- `blind-summary` counted repeated answers, ignored `original_sha256`, accepted any signed value as a choice and could not tell participants apart; the arm mapping was unsigned, so relabeling arms flipped results. Answers carry `task_sha256`; one answer per (task, key); disagreeing repeats are excluded; participants are listed by key.
- Review signatures were reported as one "verified". `review.assess` now separates integrity, key possession, declared identity and independence. An HMAC review is never independent (any process of the OS user can sign); reviewers can sign with their own SSH key (`--ssh-key`, `ssh-keygen -Y`), verified against `evals/reviewers/`.
- `--redact` stored the model command with its credentials, errors that quoted the texts, the cases path and an unkeyed sha256 of each text. Credentials are masked in every stored field (with or without `--redact`); free text is scrubbed; hashes are HMAC with a key not stored (`--redact-key` to compare runs).
- Providers: timeout now stops the process tree; output is capped; an empty answer is an error; a missing executable is not retried; Emulate network/HTTP/JSON errors become `provider_error` instead of a crash; agent CLIs started without their tool/sandbox switch get a warning; `--provider-env minimal`. The docs state that the empty working directory is not a sandbox.
- Prompts: a text containing `TEXTO>>>` could close its block and append instructions; blocks now close with a tag that carries a hash of the content. Candidates that add protocol tokens (`<final>`, a verdict, a binding) fail.
- `reunião segue quinta às 10h` lost the weekday span (false red on chat-style rewrites).
- `voznativa rewrite` raised `TypeError` on every call since v0.3.0 (`explicit` passed positionally); recorded runs had called the engine from Python, so nothing exercised the command. Found by the v0.4.0 benchmark.
- A model command printing in the Windows console code page reached the engine with accents replaced by U+FFFD.
- A judge timeout made the engine discard a candidate that had passed every gate (`provider_error`); it now ends as `needs_judgment`.
- A genre label close to the text's own (documentation on a technical README) was read as a destination change.

### Added
- Pattern Library v2 (`voznativa/data/patterns_pt_br.yml`): 27 patterns decided by genre, channel, position (opening/closing), function guards (durative gerund with a time anchor, list after a colon, attributed claims, domain senses) and frequency; 11 new families (ENEM formula, redundant connectives, gerund of consequence, misplaced officialese, closing formulas, formulaic triads, anaphora runs, repeated evaluation, pleonasm, corporate jargon, construction and collocation calques). Every pattern has rationale, legitimate uses, sources and positive + false-positive cases; a test enforces it. The weak findings needed for an edit grow with text length.
- PT-BR contextual layer (`voznativa/ptbr.py`): PT-PT forms with false friends marked meaning-sensitive, foreign terms by domain, forms of address, chat/speech forms against the target register; rewrite checks for introduced PT-PT, changed form of address and translated domain terms.
- Contextual Rewrite Planner (`voznativa/planner.py`, `voznativa plan`): per-sentence operation, reason, priority, what to preserve, dependencies, consistency and source warnings (weekday vs date); drives NO_CHANGE, the prompt and candidate ranking; results report unplanned edits and introduced findings.
- Evaluation: frozen `holdout-v040` (32 cases), frozen engine decision suite (`evals/decision/`, 30 cases), frozen `ptbr-bench-v2` with the v0.3.0 engine as an arm (`scripts/bench_v2.py`, `scripts/bench_model_wrapper.py`, `scripts/bench_engine_driver.py`), latency probe (`scripts/perf_probe.py`), LanguageTool experiment (not adopted).
- Reviewer registry for SSH-signed reviews (`evals/reviewers/`), empty.

## 0.3.0.dev0 (development; **not concluded**)

Not a release: the independent holdout, a blind human review round and CI are still open (`docs/releases/v0.3/PLAN_v0.3.0.md`).

### Added
- PT-BR number words (`vinte e três`, `mil e quinhentos reais`, `meia dúzia`, `meia hora`) compared with digits; durations compared in seconds.
- Claims inserted as a new clause inside a sentence (reported as `possible_addition`; an earlier version of this entry called it `claim_added`, a code that never existed), with a single-clause guard against false reds.
- Reversed causality across adjacent sentences (`X. Por isso, Y.`) and swapped agent/patient between named entities, including active ↔ passive.
- `--protect` / `--protect-file`: user terms that must survive (`span_missing`).
- `voznativa patterns`: genre-aware editorial findings (oficialês, ENEM-ismo, gerundismo, stacked connectives, formulas, support verbs, promotional, empty closings); descriptive, never an authorship score.
- Engine: returns NO_CHANGE without calling the model when there is no finding (`--force` overrides); targets the findings in the prompt; reports patterns before/after, voice distance to the profile and long-text drift.
- Engine: `--judge-votes` (default 2, all must agree) and one retry carrying the judge's reason after a rejection.
- Providers: retries with backoff; provider failures end as `provider_error` (exit 1) instead of a crash.
- Blind pairwise human review: `blind-tasks`, `blind-review` (signed answers), `blind-summary` (counts signed answers only).
- `scripts/llm_integration.py --redact`: stores hashes, lengths and metrics, no texts.
- Evidence: frozen `holdout-v030`, frozen `ptbr-bench-v1` with an official skill-only run, spaCy and NLI experiments (neither adopted), a synthetic-author voice experiment (inconclusive), a metadata-only Corpus Carolina pilot, `examples/` from recorded runs and a local compatibility matrix.

### Fixed
- `120 minutos` was read as 120 million (`mi` matched inside `minutos`).
- `só` was matched as the regional `sô` (accents were folded).
- Idioms read as markers in real runs: `não hesite em`, `conforme alinhado`, `cada vez mais`, `sempre à disposição`.
- `N horas` was taken as a clock time without a preposition.
- Integration and benchmark runners crashed when git was not installed.
- The installed-wheel smoke could not clean its temp dir on Windows.
- `rewrite-prompt` (skill mode) did not include the editorial findings that `rewrite` sends to the model.
- `eval` on a non-semantic file crashed with a `KeyError`; it now exits 64 with a clear message.

## 0.2.0.dev0 - 2026-10-19 (pushed to main; development version, not a release)

### Fixed (false greens found in the v0.1.0 audit; each has a regression test)
- `R$ 1.500,00` was split into `R$ 1` + `00`, so `R$ 1.500,00 -> R$ 1.900,00` passed the guard.
- Written dates (`18 de outubro de 2026`), times (`18h30`), percent with space, thousands separators and semver were fragmented into loose numbers; a date change inside the smoke case passed.
- Added numbers, dates and values were never detected; only omissions were.
- Values swapped between entities (`17 casos e 71 erros` -> `71 casos e 17 erros`) passed.
- Inline code, fenced code, paths, quotes and e-mails were not protected; URLs captured trailing punctuation.
- Benchmark `must_preserve` used substring matching (`pode` matched `não poderia`, `HTTP 409` matched `HTTP 4090`).
- Benchmark pass rate excluded missing outputs, so skipping hard cases raised the score.
- Analyzer counted `quando`, `comando` as gerunds and `semente` as an adverb; ignored `…` and spaced `–`.
- Regional guard compared region codes case-sensitively (`MG` != `mg`).
- CLI stdin was decoded with the console code page on Windows, which erased `não`.
- Idiomatic `é só` / `só que` / `não só... mas` were read as restrictive quantifiers or negation (found in a real skill-mode rewrite).
- Pre-push qualification audit:
  - collapsing a Markdown list or merging paragraphs returned `identical`, the only auto-accepted status;
  - entity presence and grounding used substrings (`Ana` found in `banana`, `17` supported by `2017`);
  - negation flips in short sentences (`Não vou.` -> `Vou.`) only needed review;
  - a JSON file with `"kind": "human"` accepted a candidate on its own;
  - a non-editable install had no `references/`; `scripts/voznativa.py` could shadow the package;
  - the judge parser rejected a real model answer with a ```json fence and a trailing comma;
  - the Voice Contract -> Emulate style mapping was never applied.

### Added
- `voznativa` Python package and CLI (`ledger`, `compare`, `judge-prompt`, `analyze`, `audit`, `region`, `drift`, `eval`, `benchmark`); legacy `scripts/*.py` are thin wrappers with the same arguments.
- Semantic Ledger: per-sentence protected spans with normalized keys plus negation, modality, quantifier, condition, causality, commitment, attribution, aspect and metadiscourse markers (`voznativa/data/markers_pt_br.json`, evidence E1, uncalibrated).
- Conservative comparison policy: only identity is auto-accepted; deterministic success is `no_deterministic_issues` with `semantic_equivalence: "unverified"`.
- Judge contract for LLM or human verdicts; a judge never overrides a deterministic fail, and self-contradictory `equivalent` verdicts are downgraded.
- Behavioral eval suites: `evals/semantic/cases.jsonl` (dev), `holdout.jsonl`, `holdout2.jsonl`.
- Content-level package validator (frontmatter, version consistency, SKILL links, YAML/JSON/JSONL parsing).
- CI: package install, Windows runner, least-privilege permissions, eval gate.
- Context Router (`route`) with explicit-hint precedence and `unknown` on weak evidence; Reference Selector (`refs`) over `references/index.yml` with a word budget.
- Project/Repository Context (`project`, `ground`): repositories are fact sources; invented paths, subcommands and flags fail; values need an explicit source.
- Voice Profile v2 (`profile`): per-habit evidence, sample support and capped confidence; maturity levels; no raw text or topic words stored.
- Voice Contract resolver (`contract`) implementing VOICE_STACK precedence with a per-feature trace; mandatory genre constraints beat explicit requests; regional and slang strength stay 0 without evidence.
- Rewrite Engine (`rewrite`, `rewrite-prompt`) with command, static and Emulate providers; retries on the dominant failure; returns the original when nothing is safe.
- Benchmark: `ptbr-v1` cases (47-58 words), judgments applied by kind, manifest recording.
- `SKILL.md` rewritten as an operational router; Claude Code plugin manifests; Codex invocation policy; `scripts/voznativa_cli.py` entry point.
- `docs/evaluation/EVALUATION.md`, `docs/research/RESEARCH_LOG.md`, `docs/policy/LICENSING.md` (license proposal only; the repository still has no license).
- Relation checks: entity role swaps, attribution swaps, reversed causal direction inside a sentence (connector orientation, causative fazer/levar) and antonym flips (13 polarity pairs); `relations.jsonl` and the frozen `holdout-relations.jsonl` (blind first run 11/12).
- Judgments bound to the sha256 of both texts; `voznativa review` records signed human reviews from an interactive terminal; unsigned human JSON becomes `human_review_claimed`.
- `evals/semantic/MANIFEST.json`: author, frozen hash, first-run result and contamination per suite; `voznativa eval --require-frozen`.
- Wheel bundles `references/` and `assets/`; CI packaging job (sdist -> wheel -> clean venv -> commands outside the checkout) on Linux and Windows; PTY check of the interactive review.
- `scripts/llm_integration.py` and `evals/integration/`: recorded runs of the engine against a real external model.

### Changed
- `mechanicality` is now a set of descriptive rates; ordinary gerunds are no longer penalized.
- Voice Drift uses length-normalized features instead of raw counts.
- Canonical Voice Stack precedence lives only in `references/VOICE_STACK.md`; mandatory genre conventions are constraints, not preferences.

## 0.1.0 - 2026-09-30

Foundation release.

### Added
- concise Agent Skill router;
- Context Router / Semantic Ledger / Voice Stack architecture;
- deterministic text analyzer;
- overlap-safe protected-span Semantic Guard;
- idiolect-oriented Voice Profile baseline;
- Regional Overfit and Dialect Mixing baseline guard;
- PT-BR, regionality and temporal-slang specifications;
- research notes for existing humanizers, ALiB, NURC and Corpus Carolina;
- regression tests and GitHub Actions CI.

### Design decisions
- semantic preservation outranks naturalness;
- author samples outrank generic regional defaults;
- regionality is distribution, not decoration;
- no AI-authorship probability score;
- no promise of detector evasion;
- observed writing features must not be converted into personal-identity inference.

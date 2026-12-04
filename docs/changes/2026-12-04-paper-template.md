# Term paper template

**Author:** Dozie  **Area:** docs
**Branch / PR:** docs/paper / #<number>

## What changed
Added `docs/paper/`, the term paper as one Markdown file per chapter, plus
a Word style file and a build script that turns them into a formatted
`term-paper.docx`.

## Why
The group chose Markdown → Word. The paper is versioned in git next to
the code, both owners can edit their chapters through pull requests, and
the diagrams and screenshots are pulled in automatically, so the Word file
can be rebuilt at any time.

## How it works

| File | Contents |
|---|---|
| `00-front-matter.md` | Title page (all items the brief lists), abstract, table of contents |
| `01-introduction.md` | Chapter One (1.1–1.6). Aim, objectives and scope already filled in from the brief |
| `02-literature-review.md` | Chapter Two (2.1–2.7) |
| `03-analysis-design.md` | Chapter Three (3.1–3.8). Architecture and flowchart figures, example program and command table filled in |
| `04-implementation.md` | Chapter Four (4.1–4.10). Environment table, 9 screenshots and test table filled in; 4.6–4.9 marked for Moses |
| `05-conclusion.md` | Chapter Five (5.1–5.3) |
| `06-references.md` | APA 7 references: 3 suggested textbooks plus scikit-learn, pandas and NumPy |
| `reference.docx` | Word styles used by the build |
| `build.sh` | `pandoc 0*.md --reference-doc reference.docx -o term-paper.docx` |

Every section still to be written holds a `> **Write:** ...` note saying
what goes there and which change note to draw from. Page targets from the
brief are in hidden comments at the top of each chapter.

**Formatting** (from `reference.docx`): A4; margins 1.25" left (binding)
and 1" elsewhere; Times New Roman 12pt; 1.5 line spacing; justified body
text; centred bold chapter headings, each starting a new page; italic
centred captions; bordered, centred tables; page numbers centred in the
footer.

`term-paper.docx` is generated, so it isn't committed.

## How to see it / test it
```
docs/paper/build.sh
open docs/paper/term-paper.docx
```
In Word, right-click "Right-click here and choose Update Field..." and
choose **Update Field** to build the table of contents.

## Evidence
The generated `term-paper.docx`.

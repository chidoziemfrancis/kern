# MiniML Compiler


MiniML is a small language for describing a machine-learning task in a few
plain commands. Our compiler translates a MiniML program into a runnable
Python script that uses pandas and scikit-learn.

```
START
DATA "data/students.csv"
FEATURES attendance, reading_hours
TARGET performance
MODEL DECISION_TREE
TRAIN
PREDICT
EVALUATE
END
```

**Scope:** loading a CSV dataset, choosing features and a target, two models
(Decision Tree and Logistic Regression), training, prediction and accuracy
evaluation. All stages are written by the team; the compiler does not use
any parser library. scikit-learn is used only by the generated Python code.

## How it works

For the full, illustrated walkthrough, lexing, the grammar, parsing,
precedence, semantic analysis, intermediate code, optimization, code
generation, and testing, each with real code and diagrams, see
**[chidoziemfrancis.github.io/kern](https://chidoziemfrancis.github.io/kern/)**.

## Project layout

| Path | What it holds | Owner |
|---|---|---|
| `miniml/frontend/` | Lexer, parser, symbol table, semantic analysis | Dozie |
| `miniml/backend/` | Intermediate code, optimizer, Python code generation, runner | Moses |
| `miniml/nodes.py` | AST and intermediate-code definitions shared by both halves | Agreed by both |
| `miniml/errors.py` | Error types for each stage | Dozie |
| `miniml/cli.py` | Command-line driver | Dozie |
| `examples/` | Sample MiniML programs, valid and invalid | Both |
| `data/` | Sample datasets | Moses |
| `output/` | Generated Python files (not committed) | Generated |
| `tests/` | Tests matching the term paper's test table (section 4.10) | Both |
| `docs/` | Grammar, diagrams, screenshots and change notes for the report | Both |
| `docs/paper/` | The term paper: one Markdown file per chapter, built into Word | Both |
| `scripts/screenshots.py` | Regenerates the screenshots in `docs/screenshots/` | Both |

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before making changes. In short:

- Work only in your own area.
- Open a pull request to `main` for every change.
- Add a change note in `docs/changes/` with each pull request. The term paper
  is written from these notes.

## Setup

Requires Python 3.10 or newer.

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run from the project folder. CSV paths are relative to it.

```
python -m miniml examples/valid_decision_tree.mml          # compile to output/valid_decision_tree.py
python -m miniml examples/valid_decision_tree.mml --run    # compile and run
python -m miniml examples/valid_decision_tree.mml -o my.py # choose the output file
```

To see what a single stage produces, add `--stage`:

| Stage | Shows |
|---|---|
| `tokens` | the lexer's tokens |
| `ast` | the syntax tree |
| `symbols` | the symbol table and any warnings |
| `ir` | the intermediate code |
| `opt` | the intermediate code after optimization |
| `py` | the generated Python |

Exit codes: `0` success, `1` compile or runtime error, `2` wrong command-line
arguments, `3` a backend stage that hasn't been written yet.

Run the tests with `python -m pytest -q`.

## Term paper

The paper is written in Markdown in [docs/paper/](docs/paper/), one file per
chapter, and built into an A4 Word document with numbered pages and chapters
starting on new pages:

```
docs/paper/build.sh        # needs pandoc; writes docs/paper/term-paper.docx
```

The build includes diagrams, screenshots and the generated Python listing.
The table of contents uses the verified page numbers in
[`contents-pages.tsv`](docs/paper/contents-pages.tsv). If you edit the Word
file, right-click the contents and choose **Update Field**. If you edit the
Markdown, check the pagination of the rebuilt document and update the TSV
before publishing a new copy.

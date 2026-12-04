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

## Architecture

<p align="center">
  <img src="docs/diagrams/architecture.png" alt="MiniML compiler architecture: source program, lexical analyser, syntax analyser, semantic analyser with symbol table, intermediate code generator, code optimizer, Python code generator, generated Python program, execution and output" width="520">
</p>

The editable source is
[docs/diagrams/architecture.excalidraw](docs/diagrams/architecture.excalidraw).
Open it at [excalidraw.com](https://excalidraw.com).

All stages are written by the team. The compiler does not use any parser
library. scikit-learn is used only by the generated Python code.

**Scope:** loading a CSV dataset, choosing features and a target, two models
(Decision Tree and Logistic Regression), training, prediction and accuracy
evaluation.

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

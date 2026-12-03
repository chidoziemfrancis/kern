# MiniML Compiler

**BU-CSC 403 Compiler Construction: group term paper**
*Design and Implementation of a Mini Domain-Specific Compiler for Machine Learning Using Python Code Generation*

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

## Compiler stages

```
source (.mml) → lexer → parser → semantic analysis + symbol table
              → intermediate code → optimizer → Python code → execution
```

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

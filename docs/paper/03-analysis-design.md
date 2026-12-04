# CHAPTER THREE: SYSTEM ANALYSIS AND DESIGN

<!-- Target: 4 pages. Material: docs/changes/2026-12-04-shared-contract.md, docs/grammar.ebnf, docs/changes/2026-12-04-semantic.md -->

## 3.1 Analysis of the Existing Approach

> **Write:** how an ML program is normally written directly in Python.
> Include a short example of the usual pandas and scikit-learn code (load,
> select, split, fit, predict, score), and point out the repeated
> boilerplate.

## 3.2 Proposed System

> **Write:** the MiniML compiler, which takes a short MiniML program,
> checks it, and generates the equivalent Python program automatically.

## 3.3 System Architecture

![Figure 3.1: Architecture of the MiniML compiler](../diagrams/architecture.png){width=75%}

> **Write:** walk through Figure 3.1 from top to bottom: what each
> component does and what it passes on (characters, tokens, AST, checked
> AST, IR, optimized IR, Python source). Explain the symbol table's role.

## 3.4 Design of the MiniML Programming Language

```
START
DATA "data/students.csv"
FEATURES attendance, reading_hours
TARGET performance
SPLIT 0.1 * 2
MODEL DECISION_TREE (max_depth = 2 + 1)
TRAIN
PREDICT
EVALUATE
END
```

: Table 3.1: MiniML commands

| Command | Meaning |
|---|---|
| `START` / `END` | Mark the beginning and end of the program |
| `DATA "file.csv"` | Load the dataset |
| `FEATURES a, b` | Columns used as inputs |
| `TARGET y` | Column to predict |
| `SPLIT 0.2` | Fraction of rows kept for testing (default 0.2) |
| `MODEL NAME (param = value)` | Choose `DECISION_TREE` or `LOGISTIC_REGRESSION`, with optional settings |
| `TRAIN` | Train the model on the training rows |
| `PREDICT` | Predict the test rows |
| `EVALUATE` | Report the accuracy |
| `# ...` | Comment, ignored |

> **Write:** a short explanation of the design choices: one statement per
> line, model names as identifiers, and arithmetic allowed in `SPLIT` and
> model settings.

## 3.5 Language Grammar Specification

> **Paste** `docs/grammar.ebnf` here as a code block, then explain the
> notation and why statement order is checked by the semantic analyser,
> not by the grammar.

## 3.6 Design of the Symbol Table

> **Write:** what is stored for each symbol (name, kind, type, value,
> line), the key scheme, and how the backend reads it. Source:
> `docs/changes/2026-12-04-semantic.md`.

## 3.7 Design of the Intermediate Representation

> **Write:** the IR instruction set (`LOAD_CSV`, `SELECT_FEATURES`,
> `SELECT_TARGET`, `SPLIT`, `INIT_MODEL`, `FIT`, `PREDICT`, `EVALUATE`),
> with a table showing each MiniML statement and the IR it becomes.
> Source: `miniml/nodes.py` and Moses's backend change notes.

## 3.8 System Flowchart

![Figure 3.2: Compilation flowchart](../diagrams/flowchart.png){width=55%}

> **Write:** explain the flow and the error check after each stage, and
> why the compiler stops at the first error.

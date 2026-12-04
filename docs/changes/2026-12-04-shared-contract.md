# Phase 0: language design and shared contract

**Author:** Dozie  **Area:** shared
**Branch / PR:** shared/contract / #<number>

## What changed
Defined the MiniML language (grammar and example programs), the data passed
from the frontend to the backend (`miniml/nodes.py`), and the compiler's error
types (`miniml/errors.py`).

## Why
Every later stage depends on these. With the AST and IR fixed, the frontend
and backend can be built in parallel. Covers term paper sections 3.4, 3.5 and
3.7, and the error-handling part of 4.10.

## How it works

**The language (`docs/grammar.ebnf`).** It extends the lecturer's example
with three features:

| Feature | Example | Why |
|---|---|---|
| `SPLIT` with arithmetic | `SPLIT 0.1 * 2` | Gives the lexer numbers and operators to recognise (4.2) and the optimizer an expression to constant-fold (4.7) |
| `MODEL` parameters | `MODEL DECISION_TREE (max_depth = 2 + 1)` | Lets the user tune the model; uses the `=`, `,`, `(`, `)` separators |
| `#` comments | `TRAIN  # fit the model` | Keeps example programs readable in the report |

The grammar describes only the *shape* of each statement. The *order* of
statements (DATA before FEATURES, TRAIN before PREDICT) is checked by the
semantic analyser. This is a deliberate design choice: it keeps the grammar
simple and produces clearer error messages ("PREDICT used before TRAIN"
instead of "unexpected token").

Model names are ordinary identifiers, not keywords. The list of supported
models lives in `SUPPORTED_MODELS`, so adding a model needs no grammar change.
Supported: `DECISION_TREE`, `LOGISTIC_REGRESSION`.

**The AST (`miniml/nodes.py`).** One class per statement (`DataStmt`,
`FeaturesStmt`, `TargetStmt`, `SplitStmt`, `ModelStmt`, `TrainStmt`,
`PredictStmt`, `EvaluateStmt`) inside a `Program`. Expressions are `Number`
or `BinOp` trees. Every node records its line and column for error messages.

**The IR (`miniml/nodes.py`).** A flat list of `Instr(op, args)`, where `op`
is one of `LOAD_CSV`, `SELECT_FEATURES`, `SELECT_TARGET`, `SPLIT`,
`INIT_MODEL`, `FIT`, `PREDICT`, `EVALUATE`. If a program has no `SPLIT`, the
IR generator inserts one using `DEFAULT_TEST_SIZE` (0.2).

**Errors (`miniml/errors.py`).** One class per stage, all derived from
`CompilerError`:

| Class | Stage | Example |
|---|---|---|
| `LexError` | lexical | `@` in the source |
| `ParseError` | syntax | missing `START` |
| `SemanticError` | semantic | `TRAIN` with no `TARGET` |
| `MiniMLRuntimeError` | runtime | CSV file does not exist |

Each prints as `<Stage> error at line L, column C: <message>`.

**Examples (`examples/`).** Two valid programs and four that each trigger one
row of the term paper's test table (section 4.10).

## How to see it / test it
```
python -m pytest tests/test_nodes.py -q
```
Expected: 7 passed.

## Evidence
None yet. Screenshots start in phase 1 (token output).

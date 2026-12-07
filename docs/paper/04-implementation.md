# CHAPTER FOUR: SYSTEM IMPLEMENTATION AND TESTING

<!-- Target: 6 pages. -->

## 4.1 Development Environment

: Table 4.1: Development environment

| Component | Technology |
|---|---|
| Implementation language | Python 3 |
| IDE | Visual Studio Code |
| Lexical analyser | Python regular expressions (`re`) |
| Syntax analyser | Hand-written recursive-descent parser |
| Intermediate representation | Python data structures (dataclasses) |
| ML library | Scikit-learn |
| Data processing | Pandas |
| Numerical processing | NumPy |
| Testing | pytest |

## 4.2 Implementation of the Lexical Analyser

The lexer (`miniml/frontend/lexer.py`) uses named groups in a single Python
regular expression to scan left to right. It recognises an identifier as a
letter followed by letters, digits or underscores, then uses a lookup table
to distinguish keywords such as `START` from ordinary identifiers. A string
is enclosed in double quotes, and a number has digits with an optional
decimal part. Separate patterns match the operators `+ - * / =`, punctuation
`, ( )` and newline separators. The lexer skips spaces, tabs and `#`
comments, appends an end-of-file token and records each token's position.

Figure 4.1 shows the source program. In the token stream (Figure 4.2),
each row gives a token's position, type and lexeme. For an invalid
character, the lexer reports its line and column (Figure 4.3).

![Figure 4.1: Sample MiniML source program](../screenshots/2026-12-04-source-program.png){width=60%}

![Figure 4.2: Token output of the lexical analyser](../screenshots/2026-12-04-lexer-tokens.png){width=48%}

![Figure 4.3: Lexical error for an invalid character](../screenshots/2026-12-04-lexer-error.png){width=64%}

## 4.3 Implementation of the Syntax Analyser

The hand-written parser (`miniml/frontend/parser.py`) dispatches on each
statement's keyword, consumes the tokens required by that rule and creates
an AST node. If the next token is wrong, `expect` reports what it expected
and what it found. The expression rules separate addition and subtraction
from multiplication and division: `1 + 2 * 3` becomes `1 + (2 * 3)` in the
AST, and repeated subtraction associates to the left.

Figure 4.4 shows the AST for the sample program. The parser checks the shape
of each statement; semantic analysis checks their order.

![Figure 4.4: Abstract syntax tree](../screenshots/2026-12-04-parser-ast.png){width=64%}

## 4.4 Implementation of Semantic Analysis

The semantic analyser walks the AST in source order. It requires one
`DATA` declaration before column selection and a `TARGET` before `TRAIN`.
When the CSV is available, the analyser reads its header and rows to check
that the target exists and is categorical and that features exist, are
numeric, do not repeat and exclude the target. The model must be
`DECISION_TREE` or `LOGISTIC_REGRESSION` with valid settings. An explicit
`SPLIT` must precede `TRAIN`, which precedes `PREDICT` and then `EVALUATE`.
A missing CSV produces a warning during compilation and an error at runtime.

![Figure 4.5: Semantic error for an undeclared target](../screenshots/2026-12-04-semantic-undeclared-target.png){width=80%}

![Figure 4.6: Semantic error for an unsupported model](../screenshots/2026-12-04-semantic-unsupported-model.png){width=90%}

## 4.5 Symbol Table Implementation

The symbol table is implemented in `miniml/frontend/symbol_table.py` as a
dictionary of `Symbol` objects. As the semantic analyser walks the tree, each
declaration becomes a symbol with its name, kind, type, value and line
number. The key scheme (`dataset`, `target`, `model`, `feature:<name>`,
`param:<name>`) supports direct lookups. For example, `feature:attendance`
retrieves the entry for the `attendance` feature without scanning the table.
The table also stores the CSV's column names and any warnings.

Each row of the printed symbol table (Figure 4.7) gives the name, kind,
type, value and line of one symbol.

![Figure 4.7: Symbol table](../screenshots/2026-12-04-symbol-table.png){width=75%}

## 4.6 Intermediate Code Generation

The IR generator (`miniml/backend/ir_gen.py`) emits one `Instr` for each
statement, using the mapping in Section 3.7. For example, `DATA` produces
`LOAD_CSV` with the file path as its argument, and `TRAIN` produces `FIT`
with no arguments. The generator inserts a default test size of 0.2 if
`SPLIT` is absent, or moves an early `SPLIT` after both column selections.
It leaves repeated commands for the optimiser to handle.

![Figure 4.8: Intermediate code](../screenshots/backend-ir.png){width=80%}

## 4.7 Code Optimization

The optimiser folds literal expressions at compile time, so `0.1 * 2`
becomes `0.2` and `2 + 1` becomes `3` (Figures 4.8–4.9). It converts a
whole-number result such as `6 / 2` to the integer `3` for `max_depth`.
It also keeps only the first `FIT`, `PREDICT` and `EVALUATE`: the workflow
has a fixed model and split, so repetition adds work and duplicate output
without changing the classification or score.

![Figure 4.9: Intermediate code after optimization](../screenshots/backend-optimized-ir.png){width=65%}

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

## 4.8 Python Code Generation

The generator (`miniml/backend/codegen.py`) emits the imports and translates
each optimised instruction into Python. For example, `LOAD_CSV` emits
`pd.read_csv(path)`, `INIT_MODEL` constructs the classifier with the folded
settings, and `FIT` calls `model.fit(X_train, y_train)`. The model and the
split both use `random_state=42`. Listing 4.1 is the complete Python program
produced from `examples/valid_decision_tree.mml` (Figure 4.1).

**Listing 4.1:** Generated Python program (`sample-generated.py`)

```{.python include="sample-generated.py"}
```

## 4.9 System Execution

The runner in `miniml/backend/runner.py` writes the generated source to a
file and executes it with the current working directory, so relative CSV
paths resolve exactly as they did during compilation. Figure 4.10 shows the
execution of the generated program. Line by line, the program loads the
dataset and reports its 60 rows and 3 columns, selects the two features and
the target, splits the data into 48 training and 12 test rows, trains the
decision tree, makes sample predictions, and finally prints the accuracy of
91.67%.

![Figure 4.10: Execution of the generated program](../screenshots/backend-run.png){width=76%}

## 4.10 System Testing and Results

: Table 4.2: Test cases

| Test | Input condition | Expected result | Observed result |
|:---:|---|---|---|
| 1 | Valid program | Compiles | Python file generated |
| 2 | Missing `START` | Syntax error | Line 2, column 1 (Fig. 4.11) |
| 3 | No target declaration | Semantic error | `TRAIN` needs `TARGET` (Fig. 4.5) |
| 4 | Unsupported model | Semantic error | `NEURAL_NET` rejected (Fig. 4.6) |
| 5 | Valid data and features | Runs | Accuracy: 91.67% (Fig. 4.10) |
| 6 | Missing CSV file | Runtime error | File not found (Fig. 4.12) |

The six cases were run with `python -m miniml` from the repository root,
adding `--run` for tests 5 and 6. Tests 2–4 fail before Python is emitted.
Test 6 compiles with a warning but fails at runtime with `FileNotFoundError`.
The decision tree correctly classified 11 of 12 test rows; logistic
regression classified 12 of 12. This single split does not establish how
well either model generalises. The automated suite also passed all 141 tests.

![Figure 4.11: Test 2, syntax error for a missing START keyword](../screenshots/2026-12-04-parser-error.png){width=90%}

![Figure 4.12: Test 6, runtime error for a missing CSV file](../screenshots/backend-runtime-error.png){width=95%}

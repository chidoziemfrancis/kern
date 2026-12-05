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

The lexical analyser is implemented in `miniml/frontend/lexer.py` using the
Python `re` module. Every kind of token has its own regular expression, and
the expressions are joined into a single master pattern with named groups.
The scanner walks the source from left to right, and the name of the group
that matches determines the token type.

Keywords such as `START`, `DATA` and `TRAIN` are recognised by matching an
identifier and then looking it up in a keyword table, which avoids the
classic bug in which a keyword pattern matches the start of a longer name.
Identifiers are a letter followed by letters, digits or underscores; strings
are text between double quotes; numbers are digits with an optional decimal
part; and the operators `+ - * / =` and the separators `, ( )` and newline
are each recognised by their own patterns. The scanner skips spaces, tabs
and `#` comments, keeps newlines as tokens because MiniML has one statement
per line, and always appends an end-of-file token so the parser never reads
past the end. Every token records its line and column so that errors point
at the exact offending character.

![Figure 4.1: Sample MiniML source program](../screenshots/2026-12-04-source-program.png){width=80%}

![Figure 4.2: Token output of the lexical analyser](../screenshots/2026-12-04-lexer-tokens.png){width=70%}

Figure 4.2 shows the token stream produced for the program in Figure 4.1:
each row gives the token's position, type and lexeme. Figure 4.3 shows a
lexical error, in which an invalid character is reported with its line and
column.

![Figure 4.3: Lexical error for an invalid character](../screenshots/2026-12-04-lexer-error.png){width=80%}

## 4.3 Implementation of the Syntax Analyser

The parser in `miniml/frontend/parser.py` is a hand-written
recursive-descent parser with one method for each rule in the grammar. Each
method consumes exactly the tokens its rule expects and builds the matching
AST node; the helper methods `peek`, `advance` and `expect` manage the token
stream and raise a syntax error stating what was expected and what was
found. The parser never needs to backtrack, because the first token of each
statement is its keyword and uniquely determines the rule to apply.

Operator precedence comes directly from the grammar's three expression
levels: `expr` handles `+` and `-`, `term` handles `*` and `/`, and `factor`
handles numbers and parentheses. Because `term` sits below `expr`, the
expression `1 + 2 * 3` is parsed as `1 + (2 * 3)`, and left-associative
loops mean `8 - 2 - 1` means `(8 - 2) - 1`. Numbers without a decimal point
become Python integers and numbers with one become floats, which matters
because scikit-learn requires whole numbers for settings such as `max_depth`.

![Figure 4.4: Abstract syntax tree](../screenshots/2026-12-04-parser-ast.png){width=80%}

Figure 4.4 shows the abstract syntax tree built for the sample program. The
parser checks only the shape of each statement; ordering problems are left
to semantic analysis.

## 4.4 Implementation of Semantic Analysis

The semantic analyser in `miniml/frontend/semantic.py` walks the AST from
top to bottom and rejects programs that follow the grammar but do not make
sense. It checks five things. First, the dataset must be declared before it
is used, and only once. Second, the target variable must be specified before
training, must exist as a column, and must be categorical, because the
supported models are classifiers. Third, every feature must exist in the
dataset, must be numeric, must not be repeated, and must not be the target.
Fourth, the model name must be one of `DECISION_TREE` and
`LOGISTIC_REGRESSION`, and any model parameters must be known and within
their allowed ranges. Fifth, the commands must appear in a valid sequence:
`SPLIT` before `TRAIN`, `TRAIN` before `PREDICT`, and `PREDICT` before
`EVALUATE`. When the analyser reaches `DATA`, it also opens the CSV file with
Python's `csv` module and reads the header and rows, so column names and
types are checked before any Python is generated. If the file is missing,
the analyser records a warning and lets the error surface later as a runtime
error, as the test plan requires.

![Figure 4.5: Semantic error for an undeclared target](../screenshots/2026-12-04-semantic-undeclared-target.png){width=80%}

![Figure 4.6: Semantic error for an unsupported model](../screenshots/2026-12-04-semantic-unsupported-model.png){width=90%}

## 4.5 Symbol Table Implementation

The symbol table is implemented in `miniml/frontend/symbol_table.py` as a
dictionary of `Symbol` objects. As the semantic analyser walks the tree, each
declaration becomes a symbol with its name, kind, type, value and line
number. The key scheme (`dataset`, `target`, `model`, `feature:<name>`,
`param:<name>`) makes lookups constant-time, and the table exposes the
properties the backend needs. The table also stores the CSV's column names
and any warnings.

![Figure 4.7: Symbol table](../screenshots/2026-12-04-symbol-table.png){width=90%}

Figure 4.7 shows the symbol table printed for the sample program: each row
gives the name, kind, type, value and line of one symbol.

## 4.6 Intermediate Code Generation

The intermediate code generator in `miniml/backend/ir_gen.py` walks the
validated AST and emits one `Instr` per statement, in order: `DATA` becomes
`LOAD_CSV`, `FEATURES` becomes `SELECT_FEATURES`, `TARGET` becomes
`SELECT_TARGET`, `SPLIT` becomes `SPLIT`, `MODEL` becomes `INIT_MODEL`,
`TRAIN` becomes `FIT`, `PREDICT` becomes `PREDICT`, and `EVALUATE` becomes
`EVALUATE`. If the program has no `SPLIT`, a default one with a test size of
0.2 is inserted just before the first `FIT`. A `SPLIT` written before the
data has been loaded is moved to just after the `LOAD_CSV` and both `SELECT`
instructions, so the generated program never references data before it
exists. Repeated `TRAIN`, `PREDICT` and `EVALUATE` statements are kept in the
IR deliberately; the optimiser removes them.

![Figure 4.8: Intermediate code](../screenshots/backend-ir.png){width=80%}

## 4.7 Code Optimization

The optimiser in `miniml/backend/optimizer.py` runs two simple passes. The
first is constant folding: expressions such as `0.1 * 2` in `SPLIT` and
`2 + 1` in a model setting are evaluated at compile time, so the IR carries
the finished values. Whole-number floats are normalised to integers, so
`max_depth = 6 / 2` produces `3`, not `3.0`. The second pass removes
redundant instructions: repeated `FIT`, `PREDICT` and `EVALUATE`
instructions are dropped, keeping only the first of each. Both techniques
are appropriate here because the expressions are constants written directly
in the source and because repeated training or evaluation has no effect on
the result, so the transformed program is smaller and runs the same.

![Figure 4.9: Intermediate code after optimization](../screenshots/backend-optimized-ir.png){width=80%}

Comparing Figure 4.8 with Figure 4.9 shows the effect: `0.1 * 2` becomes
`0.2` and `2 + 1` becomes `3`.

## 4.8 Python Code Generation

The code generator in `miniml/backend/codegen.py` translates each optimised
instruction into a line of Python. It emits the imports for pandas,
`train_test_split`, `accuracy_score` and the chosen scikit-learn model
class, then maps `LOAD_CSV` to `data = pd.read_csv(...)`,
`SELECT_FEATURES` to `X = data[[...]]`, `SELECT_TARGET` to
`y = data[...]`, `SPLIT` to a `train_test_split` call, `INIT_MODEL` to
`model = Class(...)`, `FIT` to `model.fit(...)`, `PREDICT` to
`model.predict(...)`, and `EVALUATE` to an accuracy calculation followed by
a print. `random_state=42` is used for both the split and the model so that
the results are reproducible. Listing 4.1 is the complete program generated
from `examples/valid_decision_tree.mml` (Figure 4.1).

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

![Figure 4.10: Execution of the generated program](../screenshots/backend-run.png){width=90%}

## 4.10 System Testing and Results

: Table 4.2: Test cases

| Test | Input condition | Expected result | Observed result |
|:---:|---|---|---|
| 1 | Valid MiniML program | Successful compilation | Compiled to output/valid_decision_tree.py |
| 2 | Missing START keyword | Syntax error | Syntax error at line 2, column 1 |
| 3 | Undeclared target variable | Semantic error | Semantic error at line 6: TRAIN needs TARGET |
| 4 | Unsupported model | Semantic error | Semantic error at line 6: unsupported model |
| 5 | Valid dataset and features | Successful execution | Ran; accuracy 91.67% |
| 6 | Missing CSV file | Runtime error | Runtime error: FileNotFoundError |

The six test cases follow the brief's table. Test 1 compiles the valid
program successfully. Test 2, a program missing the `START` keyword, is
rejected by the parser with a syntax error pointing at line 2, column 1
(Figure 4.11). Test 3, a program that trains without declaring a target, is
rejected by the semantic analyser (Figure 4.5), and test 4, an unsupported
model, is rejected with a semantic error naming the supported models
(Figure 4.6). Test 5 runs a valid program end to end and reports an
accuracy of 91.67% (Figure 4.10). Test 6 compiles a program whose CSV file
does not exist with a warning, and then fails at run time with a
`FileNotFoundError` (Figure 4.12). Finally, Figure 4.13 shows the automated
pytest suite: 141 tests, all passing.

![Figure 4.11: Test 2, syntax error for a missing START keyword](../screenshots/2026-12-04-parser-error.png){width=90%}

![Figure 4.12: Test 6, runtime error for a missing CSV file](../screenshots/backend-runtime-error.png){width=95%}

![Figure 4.13: Automated test results](../screenshots/tests.png){width=90%}

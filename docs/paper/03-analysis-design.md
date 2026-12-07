# CHAPTER THREE: SYSTEM ANALYSIS AND DESIGN

<!-- Target: 4 pages. -->

## 3.1 Analysis of the Existing Approach

In a handwritten Python classifier, the programmer imports pandas and
scikit-learn, loads the CSV with `read_csv`, selects the feature and target
columns and calls `train_test_split`. After constructing the classifier,
the programmer calls `fit`, `predict` and `accuracy_score`. The dataset,
columns and model may change between tasks, but these steps are repeated.
MiniML generates that boilerplate from the commands described in Section 3.4.

## 3.2 Proposed System

MiniML accepts a short program and generates runnable Python that loads the
CSV, trains the selected classifier and reports test accuracy.

## 3.3 System Architecture

![Figure 3.1: Architecture of the MiniML compiler](../diagrams/architecture.png){width=54%}

Figure 3.1 traces the source through tokens, an abstract syntax tree,
validated instructions, optimised IR and executable Python. The semantic
analyser records and consults declarations in the symbol table; the IR
generator lowers the validated tree directly.

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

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

Programs use one command per line. Model names are identifiers, and `SPLIT`
and model settings accept constant arithmetic expressions.

## 3.5 Language Grammar Specification

```
program        = { NL } , "START" , NL , { statement , NL } , "END" , { NL } ;

statement      = data_stmt | features_stmt | target_stmt | split_stmt
               | model_stmt | "TRAIN" | "PREDICT" | "EVALUATE" ;
data_stmt      = "DATA" , STRING ;
features_stmt  = "FEATURES" , IDENT , { "," , IDENT } ;
target_stmt    = "TARGET" , IDENT ;
split_stmt     = "SPLIT" , expr ;
model_stmt     = "MODEL" , IDENT , [ "(" , param , { "," , param } , ")" ] ;
param          = IDENT , "=" , expr ;
expr           = term , { ( "+" | "-" ) , term } ;
term           = factor , { ( "*" | "/" ) , factor } ;
factor         = NUMBER | "(" , expr , ")" ;
IDENT          = letter , { letter | digit | "_" } ;
NUMBER         = digit , { digit } , [ "." , digit , { digit } ] ;
STRING         = '"' , { character - ( '"' | newline ) } , '"' ;
NL             = newline , { newline } ;
```

In this EBNF, `{ x }` means repetition, `[ x ]` marks an optional item, and
`|` separates alternatives. The lexer ignores spaces, tabs and `#` comments.
The semantic analyser checks statement order separately, so it can report a
specific error such as `PREDICT` before `TRAIN`.

## 3.6 Design of the Symbol Table

The symbol table stores everything the compiler learns about declared names.
Each symbol holds five attributes: its `name`, its `kind` (dataset, feature,
target, split, model or parameter), its `type` (for example a column type or
a model class), a `value` with extra information, and the `line` on which it
was declared. Symbols are kept in a dictionary whose keys encode the kind,
such as `dataset`, `target`, `model`, `feature:<name>` and `param:<name>`, so
lookups take constant time on average. The table also records the CSV's
column names, warnings, and the `trained` and `predicted` flags used in
order checks. Properties such as `dataset`, `features`, `target` and `model`
let callers retrieve declarations without knowing the internal keys.

## 3.7 Design of the Intermediate Representation

Between semantic analysis and code generation, the checked AST is lowered
into an intermediate representation: a flat list of `Instr(op, args)`
instructions. The instruction set has eight operations, one for each
meaningful action in the language:

| MiniML statement | IR instruction |
|---|---|
| `DATA "file.csv"` | `LOAD_CSV (path)` |
| `FEATURES a, b` | `SELECT_FEATURES (names)` |
| `TARGET y` | `SELECT_TARGET (name)` |
| `SPLIT 0.2` | `SPLIT (test_size)` |
| `MODEL NAME (...)` | `INIT_MODEL (name, params)` |
| `TRAIN` | `FIT` |
| `PREDICT` | `PREDICT` |
| `EVALUATE` | `EVALUATE` |

A flat list is easy to optimise and easy to translate into code. If the
program contains no `SPLIT`, the IR generator inserts one using the default
test size of 0.2 just before the first `FIT`, so the generated program is
always complete.

## 3.8 System Flowchart

![Figure 3.2: Compilation flowchart](../diagrams/flowchart.png){width=47%}

Figure 3.2 shows when compilation stops: the source file must be readable,
the lexer must recognise every token, the parser must accept the syntax, and
semantic checks must pass. Diagnostics for source errors identify the line
and column. Successful compilation writes a Python file. With `--run`, the
driver also executes it and reports runtime failures such as a missing CSV.

# CHAPTER THREE: SYSTEM ANALYSIS AND DESIGN

<!-- Target: 4 pages. -->

## 3.1 Analysis of the Existing Approach

A machine-learning program is conventionally written directly in Python. The
programmer imports pandas and scikit-learn, loads the dataset, selects the
feature and target columns, splits the rows, creates and trains a model,
predicts and scores. A minimal decision-tree program looks like this:

```python
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score

data = pd.read_csv("data/students.csv")
X = data[["attendance", "reading_hours"]]
y = data["performance"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)
model = DecisionTreeClassifier(max_depth=3, random_state=42)
model.fit(X_train, y_train)
predictions = model.predict(X_test)
print(accuracy_score(y_test, predictions))
```

The task itself is simple, but the program contains a great deal of
repeated, mechanical boilerplate: the imports, the loading call, the column
selection, the train/test split and the scoring call must all be written out
every time. Small mistakes — a forgotten import or a wrong argument name —
are easy to make and produce errors that beginners find hard to interpret.

## 3.2 Proposed System

The proposed system is the MiniML compiler. It accepts a short program
written in the MiniML language and carries out the full compilation
pipeline: lexical analysis, syntax analysis, semantic analysis with a symbol
table, intermediate code generation, optimisation, and Python code
generation. The result is a complete, runnable Python program equivalent to
the hand-written example above, produced automatically and checked for
errors at every stage.

## 3.3 System Architecture

![Figure 3.1: Architecture of the MiniML compiler](../diagrams/architecture.png){width=75%}

Figure 3.1 shows the architecture of the compiler. The source program enters
at the top as characters. The lexical analyser groups the characters into
tokens and passes the token stream to the syntax analyser, which checks the
grammar and builds an abstract syntax tree. The semantic analyser walks the
tree, records declarations in the symbol table, and checks that the program
makes sense, producing a checked AST. The intermediate code generator then
lowers the checked AST into a flat list of instructions, and the code
optimiser improves that list. Finally the Python code generator translates
the optimised instructions into Python source, which is written to a file
and executed to produce the output. The symbol table sits to one side: the
semantic analyser writes to it and the intermediate code generator reads
from it, so every declared name and its attributes are available where
needed.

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

The language is deliberately small and declarative. A program is written as
one command per line, so the layout mirrors the pipeline the user is
describing. Model names are ordinary identifiers rather than keywords, which
means adding a model later needs no grammar change; the supported models are
listed in a separate table. Arithmetic expressions are allowed in `SPLIT`
and in model settings, which gives the lexer numbers and operators to
recognise and gives the optimiser an expression to fold.

## 3.5 Language Grammar Specification

The grammar is written in a simple EBNF-like notation:

```
(* MiniML grammar. Statement order is checked by the semantic analyser. *)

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

(* Ignored: spaces, tabs, and "#" comments to end of line.
   Keywords: START END DATA FEATURES TARGET SPLIT MODEL TRAIN PREDICT EVALUATE *)
```

In this notation, `{ x }` means zero or more repetitions, `[ x ]` means an
optional item, and `|` separates alternatives. The grammar describes only
the *shape* of each statement, not the order in which statements may appear.
The order (DATA before FEATURES, TRAIN before PREDICT, and so on) is checked
by the semantic analyser instead. This is a deliberate design choice: it
keeps the grammar small and produces clearer error messages such as
"PREDICT used before TRAIN" rather than a generic "unexpected token".

## 3.6 Design of the Symbol Table

The symbol table stores everything the compiler learns about declared names.
Each symbol holds five attributes: its `name`, its `kind` (dataset, feature,
target, split, model or parameter), its `type` (for example a column type or
a model class), a `value` with extra information, and the `line` on which it
was declared. Symbols are kept in a dictionary whose keys encode the kind,
such as `dataset`, `target`, `model`, `feature:<name>` and `param:<name>`, so
lookups take constant time. The table also records the CSV's column names,
any warnings, and two flags (`trained`, `predicted`) used by the order
checks. The backend reads the table through simple properties — `dataset`,
`features`, `target`, `model`, `params` and `test_size` — so the front and
back ends are decoupled.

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

![Figure 3.2: Compilation flowchart](../diagrams/flowchart.png){width=55%}

Figure 3.2 shows the complete compilation process. The driver reads the
source file and then runs four checks in order: the file must be readable,
the program must tokenise, the tokens must parse, and the resulting tree
must pass semantic analysis. After each check a decision diamond sends any
error to a report that prints the line, the column and a caret, and the
compiler stops with exit code 1. If all checks pass, any warnings are
printed, the intermediate code is generated and optimised, the Python
program is written to a file, and the program is either left for the user or
executed immediately with `--run`, where a final check catches runtime
errors such as a missing CSV file.

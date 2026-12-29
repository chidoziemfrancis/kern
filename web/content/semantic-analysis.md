## Valid shape, wrong meaning

The parser from two parts ago will happily accept this:

```text
START
EVALUATE
END
```

Every token is where the grammar says a token can be, `EVALUATE` is a
legal statement, so there's nothing for a parser to object to. But it's
nonsense: there's no model to evaluate, no predictions made, nothing
trained. The grammar only ever described *shape*. Catching this, and the
dozens of ways a MiniML program can be shaped correctly but still not make
sense, is semantic analysis's job. It asks five questions of every
program:

1. Is the dataset declared, and only once, before anything needs it?
2. Is a target specified, does it exist, and can it actually be predicted?
3. Are the chosen features real columns, numeric, and not the target?
4. Is the model one MiniML actually supports, with valid settings?
5. Do `TRAIN`, `PREDICT`, and `EVALUATE` happen in that order?

## Remembering what you've seen: the symbol table

Answering those questions means remembering things as you go, what the
dataset's columns are, which name is the target, what `DATA` already
appeared. That's what a symbol table is for. MiniML's
(`miniml/frontend/symbol_table.py`) is a thin wrapper over a dictionary:

```python
@dataclass
class Symbol:
    name: str
    kind: str   # dataset | feature | target | split | model | param
    type: str
    value: object = None
    line: int = 0


class SymbolTable:
    def __init__(self):
        self.symbols: dict[str, Symbol] = {}
        self.columns: list[str] | None = None
        self.warnings: list[str] = []
        self.trained = False
        self.predicted = False

    def define(self, key: str, symbol: Symbol) -> None:
        self.symbols[key] = symbol

    def lookup(self, key: str) -> Symbol | None:
        return self.symbols.get(key)
```

Every declaration becomes a `Symbol`: its name, what *kind* of thing it is,
a type, an optional value, and the line it came from, so an error about it
later can still point somewhere useful. The keys are deliberately simple:
`"dataset"`, `"target"`, `"model"`, `"split"`, and then `"feature:attendance"`,
`"param:max_depth"`, one entry per feature or parameter. Because it's a
plain dictionary, checking "has this been declared" or "what's its type"
is a single constant-time lookup, no searching.

The backend never touches `.symbols` directly. It reads through small
properties instead:

```python
@property
def dataset(self) -> str | None:
    return self._name("dataset")

@property
def features(self) -> list[str]:
    return [s.name for s in self.of_kind("feature")]

@property
def params(self) -> dict[str, Expr]:
    return {s.name: s.value for s in self.of_kind("param")}
```

That's a small but deliberate seam: the frontend can change exactly how
symbols are stored, keys, structure, whatever, without the backend
noticing, as long as these properties keep answering the same questions.

## Walking the tree once

The analyzer (`miniml/frontend/semantic.py`) walks the AST from top to
bottom exactly once, dispatching on each statement's type:

```python
def run(self, program: Program) -> SymbolTable:
    for stmt in program.statements:
        match stmt:
            case DataStmt():
                self.visit_data(stmt)
            case FeaturesStmt():
                self.visit_features(stmt)
            case TargetStmt():
                self.visit_target(stmt)
            case SplitStmt():
                self.visit_split(stmt)
            case ModelStmt():
                self.visit_model(stmt)
            case TrainStmt():
                self.visit_train(stmt)
            case PredictStmt():
                self.visit_predict(stmt)
            case EvaluateStmt():
                self.visit_evaluate(stmt)
    if not self.table.trained:
        self.warn("program never trains a model (no TRAIN)", program)
    return self.table
```

Same idea as the parser's dispatch dictionary, one statement type, one
handler, except this time it's Python's structural pattern matching
(`match`/`case`) doing the routing instead of a dict lookup. Each `visit_*`
method both checks its statement and records what it learned in
`self.table`.

## Reading the CSV before generating any Python

Here's a decision that's easy to miss the importance of: `visit_data`
doesn't wait until the program runs to find out what columns exist.

```python
def visit_data(self, stmt: DataStmt) -> None:
    self.declare_once("DATA", stmt)
    try:
        with open(self.base_dir / stmt.path, newline="", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            header = next(reader, None)
            rows = [row for _, row in zip(range(MAX_ROWS), reader)]
    except FileNotFoundError:
        self.warn(f"dataset '{stmt.path}' not found; column checks skipped", stmt)
        self.table.define("dataset", Symbol(
            stmt.path, "dataset", "csv", "not found (checked at runtime)", stmt.line))
        return
    ...
    self.data = {
        name: [row[i] for row in rows if i < len(row)] for i, name in enumerate(header)
    }
```

It opens the CSV right then, with the plain `csv` module rather than
pandas (there's no need for a whole dataframe just to read a header and
check column types), and keeps up to 10,000 rows in memory as
`self.data`. That's what lets `FEATURES attendance, reading_hours` be
checked against *real column names* before a single line of Python is
generated.

Notice what happens when the file is missing: not an error, a *warning*.
The analyzer still lets the program through, it has nothing to check
columns against, so it skips those checks, and lets the missing file
become a runtime error later, when the generated program actually tries
to open it. That's a deliberate split: a missing file is a problem with
the *environment*, not with the *program's meaning*, so it's not semantic
analysis's job to report it.

## Checking features and the target

```python
def visit_features(self, stmt: FeaturesStmt) -> None:
    self.need_dataset("FEATURES", stmt)
    self.declare_once("FEATURES", stmt)
    for name in stmt.names:
        if f"feature:{name}" in self.table:
            raise self.error(f"feature '{name}' listed twice", stmt)
        self.check_column(name, stmt)
        if name == self.table.target:
            raise self.error(f"'{name}' is the target and cannot also be a feature", stmt)
        kind = self.column_type(name)
        if kind == "text":
            raise self.error(
                f"feature '{name}' is not numeric; models need numeric features", stmt)
        self.table.define(f"feature:{name}", Symbol(name, "feature", kind, None, stmt.line))
```

Four checks on every single feature name: not declared twice, actually a
column in the CSV (`check_column`), not secretly the target column, and
numeric (`column_type` reads the real values from `self.data` and tests
each one with Python's own `float()`). `visit_target` runs the mirror
image of this, plus one more thing: it reads the column's actual values
and insists there are at least two distinct classes, "a target with one
value isn't something you can predict, it's a constant."

## Model names and their settings

Rather than hard-coding "if DECISION_TREE then check max_depth, if
LOGISTIC_REGRESSION then check C" by hand, MiniML describes what's
allowed once, as data:

```python
@dataclass(frozen=True)
class ParamSpec:
    type: type
    minimum: float
    strict: bool = False  # True: value must be greater than minimum


MODEL_PARAMS: dict[str, dict[str, ParamSpec]] = {
    "DECISION_TREE": {
        "max_depth": ParamSpec(int, 1),
        "min_samples_split": ParamSpec(int, 2),
        "min_samples_leaf": ParamSpec(int, 1),
    },
    "LOGISTIC_REGRESSION": {
        "max_iter": ParamSpec(int, 1),
        "C": ParamSpec(float, 0, strict=True),
    },
}
```

`visit_model` then just looks up the spec for whatever name and parameter
it's given, and checks the actual value (computed with the same
`evaluate()` the parser's arithmetic eventually feeds into) against it:
right type, at or above the minimum. Adding a third model later, or a new
tunable parameter on an existing one, means adding an entry to this table.
It doesn't mean adding a new branch of `if`/`elif` anywhere.

## Order: declared once, run as many times as you like

```python
def visit_train(self, stmt: TrainStmt) -> None:
    missing = [k for k in ("DATA", "FEATURES", "TARGET", "MODEL") if k not in self.declared]
    if missing:
        raise self.error(f"TRAIN needs {', '.join(missing)} declared first", stmt)
    if self.table.trained:
        self.warn("repeated TRAIN has no effect", stmt)
    self.table.trained = True
```

`TRAIN` before its prerequisites exist is a hard error, there's genuinely
nothing to train. A *second* `TRAIN`, though, only gets a warning: it's
harmless, just pointless, so the program is still allowed to continue.
(The optimizer, in a later part, is what actually removes that redundant
second `TRAIN` from the generated program.) `PREDICT` and `EVALUATE`
follow the same pattern one step further down the chain: `PREDICT` needs
`TRAIN` to have happened first, `EVALUATE` needs `PREDICT` to have
happened first. Three checks, one each, and between them they enforce the
entire required sequence the assignment brief asks for.

## What the symbol table looks like, for real

Running the analyzer on the example from earlier parts prints exactly
this:

```text
NAME               KIND     TYPE        VALUE                                LINE
-----------------  -------  ----------  -----------------------------------  ----
data/students.csv  dataset  csv         3 columns, 60 rows                   3
attendance         feature  numeric                                          4
reading_hours      feature  numeric                                          4
performance        target   text        classes: fail, pass                  5
test_size          split    float       0.1 * 2                              6
DECISION_TREE      model    classifier  sklearn.tree.DecisionTreeClassifier  7
max_depth          param    int         2 + 1                                7
```

Notice `test_size` still shows `0.1 * 2`, not `0.2`. The analyzer
evaluates it (with the same `evaluate()` used for model parameters) just
long enough to check it's between 0 and 1, but the symbol it stores keeps
the original, unfolded expression. Turning `0.1 * 2` into `0.2` is the
optimizer's job, not semantic analysis's, a boundary we'll see cross over
in a couple of parts.

## What errors look like

```text
FEATURES used before DATA
Semantic error at line 2, column 1: FEATURES used before DATA;
declare the dataset first

training without a target
Semantic error at line 6, column 1: TRAIN needs TARGET declared first

an unsupported model
Semantic error at line 6, column 1: unsupported model 'NEURAL_NET'
(supported: DECISION_TREE, LOGISTIC_REGRESSION)

predicting before training
Semantic error at line 7, column 1: PREDICT used before TRAIN

SPLIT 1 / 0
Semantic error at line 4, column 9: division by zero
```

Every one of these programs is perfectly grammatical. Semantic analysis
is the only stage that knows any of them is wrong.

## Try it yourself

```
python -m miniml.frontend.semantic examples/valid_decision_tree.mml
python -m miniml.frontend.semantic examples/err_undeclared_target.mml
```

The first prints the symbol table shown above; the second prints one of
the errors above it. The semantic analyser and symbol table together have
43 tests, covering every check in this part.

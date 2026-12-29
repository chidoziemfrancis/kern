## Why lower the tree at all

By the end of semantic analysis, a MiniML program is a validated `Program`
object: a list of eight different kinds of statement, some holding nested
`BinOp`/`Number` expression trees, plus a symbol table off to the side.
That's a fine shape for *checking* a program, every statement type has its
own fields, exactly what it needs. It's an awkward shape for what comes
next: optimizing the program, and generating Python from it. Both of those
stages would rather deal with one simple, uniform thing, repeated, than
eight different Python classes each needing their own case.

That uniform thing is called intermediate code, or IR: a flat list of
small instructions, each shaped exactly like every other one.

## The instruction set

```python
class Op(Enum):
    LOAD_CSV = auto()         # (path,)
    SELECT_FEATURES = auto()  # (names,)
    SELECT_TARGET = auto()    # (name,)
    SPLIT = auto()            # (test_size,)
    INIT_MODEL = auto()       # (model_name, params)
    FIT = auto()
    PREDICT = auto()
    EVALUATE = auto()


@dataclass(frozen=True)
class Instr:
    op: Op
    args: tuple = ()
```

Eight operations, one for each meaningful action a MiniML program can
take, and exactly the same two fields on every single one: which
operation, and a tuple of arguments. `FIT`, `PREDICT`, and `EVALUATE` take
no arguments at all, they just are the action. Compare that to the AST,
where `DataStmt`, `ModelStmt`, and `TrainStmt` are three unrelated Python
classes with three different shapes; here they're all just `Instr`s.

## One instruction per statement

`generate_ir` (`miniml/backend/ir_gen.py`) walks the validated program
once and emits one `Instr` per statement, in the order they appear:

```python
def generate_ir(program: Program, table: SymbolTable) -> list[Instr]:
    ir: list[Instr] = []

    for stmt in program.statements:
        match stmt:
            case DataStmt():
                ir.append(Instr(Op.LOAD_CSV, (stmt.path,)))
            case FeaturesStmt():
                ir.append(Instr(Op.SELECT_FEATURES, (tuple(stmt.names),)))
            case TargetStmt():
                ir.append(Instr(Op.SELECT_TARGET, (stmt.name,)))
            case SplitStmt():
                ir.append(Instr(Op.SPLIT, (stmt.test_size,)))
            case ModelStmt():
                ir.append(Instr(Op.INIT_MODEL, (stmt.name, dict(stmt.params))))
            case TrainStmt():
                ir.append(Instr(Op.FIT))
            case PredictStmt():
                ir.append(Instr(Op.PREDICT))
            case EvaluateStmt():
                ir.append(Instr(Op.EVALUATE))
    ...
```

Same `match`/`case` dispatch idea as the semantic analyser, one branch per
statement type, nothing clever. The one thing worth noticing:
`stmt.test_size` in the `SplitStmt` case is still the original expression
tree, `BinOp('*', Number(0.1), Number(2))` for `SPLIT 0.1 * 2`, not a
computed number. Generating IR isn't where arithmetic gets simplified;
that's a different stage, coming up next part.

## A default you never asked for

What if a program never writes `SPLIT` at all? scikit-learn's
`train_test_split` still has to be called with *some* test size, so one
is inserted automatically:

```python
split = next((i for i in ir if i.op is Op.SPLIT), None)
if split is None:
    split = Instr(Op.SPLIT, (DEFAULT_TEST_SIZE,))
    ir.insert(_first(ir, Op.FIT, default=len(ir)), split)
```

and the test that pins this down:

```python
def test_ir_gen_inserts_default_split_before_fit():
    program = Program([
        DataStmt("data.csv", line=1, col=1),
        FeaturesStmt(["a"], line=2, col=1),
        TargetStmt("y", line=3, col=1),
        ModelStmt("DECISION_TREE", line=4, col=1),
        TrainStmt(line=5, col=1),
    ])
    ir = generate_ir(program, SymbolTable())

    assert [i.op for i in ir] == [
        Op.LOAD_CSV, Op.SELECT_FEATURES, Op.SELECT_TARGET, Op.INIT_MODEL, Op.SPLIT, Op.FIT,
    ]
    assert ir[4].args == (0.2,)
```

No `SplitStmt` anywhere in that program, and yet `Op.SPLIT` shows up in
the IR regardless, carrying `DEFAULT_TEST_SIZE` (0.2), inserted right
before `FIT`. The AST never has to know this default exists; it's purely
an IR-generation concern.

## A bug that only shows up here

The semantic analyser, a part ago, only insisted `SPLIT` come before
`TRAIN`, it can legally appear anywhere before that, even before `DATA`:

```text
SPLIT 0.25
DATA "data.csv"
TARGET y
MODEL DECISION_TREE
FEATURES a
TRAIN
```

That's semantically fine, nothing here makes the *program's meaning*
ambiguous. But naively translated to IR in writing order, `SPLIT` would
come out *before* `LOAD_CSV`, and the generated Python would try to split
a dataset that doesn't exist yet, a `NameError` neither the lexer, parser,
nor semantic analyser would ever catch, because none of them run the
generated code.

So `generate_ir` fixes it, after the fact:

```python
DATA_OPS = (Op.LOAD_CSV, Op.SELECT_FEATURES, Op.SELECT_TARGET)

def _move_after_data_ready(ir: list[Instr], split: Instr) -> None:
    ready = max((i for i, instr in enumerate(ir) if instr.op in DATA_OPS), default=-1)
    index = ir.index(split)
    if index < ready:
        ir.pop(index)
        ir.insert(ready, split)
```

It finds the last position among `LOAD_CSV`/`SELECT_FEATURES`/
`SELECT_TARGET`, call it `ready`, and if `SPLIT` currently sits earlier
than that, it's removed and reinserted right at `ready`. Run the
six-statement program above through `generate_ir`, and the test confirms
exactly that reordering:

```python
def test_ir_gen_moves_early_split_after_data_is_ready():
    program = Program([
        SplitStmt(Number(0.25)),
        DataStmt("data.csv"),
        TargetStmt("y"),
        ModelStmt("DECISION_TREE"),
        FeaturesStmt(["a"]),
        TrainStmt(),
    ])
    assert [i.op for i in generate_ir(program, SymbolTable())] == [
        Op.LOAD_CSV, Op.SELECT_TARGET, Op.INIT_MODEL, Op.SELECT_FEATURES,
        Op.SPLIT, Op.FIT,
    ]
```

`SPLIT` was statement one in the source, and it's instruction five in the
IR. A `SPLIT` already written after the data is loaded is left exactly
where it was, there's a second test (`test_ir_gen_keeps_split_written_after_data`)
that checks this move doesn't fire needlessly.

## Repeats reach the IR on purpose

```python
def test_ir_gen_preserves_repeated_actions():
    program = Program([
        DataStmt("data.csv", line=1, col=1),
        FeaturesStmt(["a"], line=2, col=1),
        TargetStmt("y", line=3, col=1),
        ModelStmt("DECISION_TREE", line=4, col=1),
        TrainStmt(line=5, col=1),
        TrainStmt(line=6, col=1),
        PredictStmt(line=7, col=1),
        PredictStmt(line=8, col=1),
    ])
    ir = generate_ir(program, SymbolTable())

    assert [i.op for i in ir].count(Op.FIT) == 2
    assert [i.op for i in ir].count(Op.PREDICT) == 2
```

The semantic analyser only *warns* about a repeated `TRAIN`, it doesn't
remove it, and `generate_ir` doesn't either, both `FIT` instructions make
it into the list. That's a deliberate hand-off, not an oversight: removing
redundant instructions is the optimizer's job specifically, which is
exactly where the next part picks up.

## Try it yourself

```
python -m miniml examples/valid_decision_tree.mml --stage ir
```

prints the real IR generated from the familiar example:

```text
0  LOAD_CSV        'data/students.csv'
1  SELECT_FEATURES ('attendance', 'reading_hours')
2  SELECT_TARGET   'performance'
3  SPLIT           BinOp(line=6, col=11, op='*', left=Number(..., value=0.1), right=Number(..., value=2))
4  INIT_MODEL      'DECISION_TREE', {'max_depth': BinOp(line=7, col=36, op='+', ...)}
5  FIT
6  PREDICT
7  EVALUATE
```

Notice instruction 3 still carries the full `BinOp` for `0.1 * 2`, not
`0.2`. That untouched expression is exactly what the next part, the
optimizer, turns into a plain number.

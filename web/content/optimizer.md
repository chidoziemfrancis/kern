## What "optimizing" means for a compiler this small

"Optimizer" can sound like it promises something grand, clever reordering,
eliminating whole computations, squeezing out every cycle. MiniML's does
two small, specific, honest things instead: it evaluates arithmetic that's
already knowable at compile time, and it drops instructions that would run
twice for no reason. Neither changes what a program computes. Both make
the Python that eventually gets generated shorter and cleaner than the IR
it started from.

## The problem folding solves

Recall the IR from last part still carries whole expression trees:

```text
3  SPLIT  BinOp(op='*', left=Number(0.1), right=Number(2))
```

Code generation, a couple of parts from now, is going to want to write
that argument straight into a line of Python, something like
`test_size=<here>`. Nobody wants `test_size=(0.1 * 2)` sitting in
generated code when the compiler could have just computed `0.2` itself.
That's constant folding: evaluating an expression once, during
compilation, rather than leaving it for the generated program to compute
every time it runs.

## Walking the tree down to a number

```python
def _fold(expr):
    """Evaluate a ``Number`` / ``BinOp`` tree to a Python int or float."""
    if isinstance(expr, Number):
        return expr.value
    if isinstance(expr, (int, float)):
        return expr
    left, right = _fold(expr.left), _fold(expr.right)
    if expr.op == "+":
        return left + right
    if expr.op == "-":
        return left - right
    if expr.op == "*":
        return left * right
    if expr.op == "/":
        return left / right
    raise ValueError(f"unknown operator {expr.op!r}")
```

This is the same shape of recursion as the parser's `parse_expr`/`term`/
`factor` and the semantic analyser's own `evaluate()`, walk down to the
leaves (`Number`), then combine results back up through each `BinOp`
according to its operator. By the time `_fold` returns, `BinOp('*',
Number(0.1), Number(2))` has become the plain Python float `0.2`, no tree
left at all.

## Keeping whole numbers whole

```python
def _normalize(value):
    """Turn whole floats (``3.0``) into ints (``3``) for clean codegen."""
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value
```

`_fold` alone would turn `max_depth = 6 / 2` into `3.0`, a float, because
division in Python always produces one. But semantic analysis already
insisted `max_depth` has to be a whole number, and scikit-learn's own
`max_depth` parameter expects a plain `int`, not `3.0`. `_normalize`
catches exactly this case: a float that happens to have no fractional
part becomes an honest `int` instead. The test that nails this down:

```python
def test_optimizer_keeps_whole_numbers_as_int():
    ir = [Instr(Op.INIT_MODEL, ("DECISION_TREE", {"max_depth": BinOp("/", Number(6), Number(2))}))]
    optimized = optimize(ir)

    assert optimized[0].args[1]["max_depth"] == 3
    assert isinstance(optimized[0].args[1]["max_depth"], int)
```

## Folding only where it's needed

Not every instruction carries an expression to fold. Only two do:

```python
def _fold_instr(instr: Instr) -> Instr:
    if instr.op is Op.SPLIT:
        (expr,) = instr.args
        return Instr(Op.SPLIT, (_normalize(_fold(expr)),))
    if instr.op is Op.INIT_MODEL:
        model_name, params = instr.args
        folded = {name: _normalize(_fold(expr)) for name, expr in params.items()}
        return Instr(Op.INIT_MODEL, (model_name, folded))
    return instr
```

`SPLIT` holds one expression (the test size); `INIT_MODEL` holds a whole
dictionary of them (one per model parameter), folded with a dictionary
comprehension. Everything else, `LOAD_CSV`, `FIT`, `PREDICT`, whatever,
falls through to `return instr` completely unchanged, there's nothing in
them that could ever be a `BinOp` in the first place.

## Dropping what would just run twice

The optimizer's other job happens in the same pass, right where each
instruction gets considered:

```python
def optimize(ir: list[Instr]) -> list[Instr]:
    """Return an optimized copy of ``ir``."""
    result: list[Instr] = []
    seen = {Op.FIT: False, Op.PREDICT: False, Op.EVALUATE: False}

    for instr in ir:
        if instr.op in seen:
            if seen[instr.op]:
                continue
            seen[instr.op] = True
        result.append(_fold_instr(instr))

    return result
```

Remember from two parts ago that a repeated `TRAIN`, `PREDICT`, or
`EVALUATE` statement reaches the IR on purpose, semantic analysis only
warns about it, it doesn't remove it. This is where that debt gets paid:
`seen` tracks whether `FIT`/`PREDICT`/`EVALUATE` has already come through
once, and `continue` silently drops every instance after the first.
Everything else (`LOAD_CSV`, `SELECT_FEATURES`, and so on) isn't in
`seen` at all, so it's appended unconditionally, there's nothing to
deduplicate about loading a CSV once.

```python
def test_optimizer_removes_duplicate_actions():
    ir = [
        Instr(Op.FIT), Instr(Op.FIT),
        Instr(Op.PREDICT), Instr(Op.PREDICT),
        Instr(Op.EVALUATE), Instr(Op.EVALUATE),
    ]
    assert [i.op for i in optimize(ir)] == [Op.FIT, Op.PREDICT, Op.EVALUATE]
```

Six instructions in, three out, one of each.

## Before and after, on the real example

```
python -m miniml examples/valid_decision_tree.mml --stage ir
```

```text
3  SPLIT           BinOp(op='*', left=Number(0.1), right=Number(2))
4  INIT_MODEL      'DECISION_TREE', {'max_depth': BinOp(op='+', left=Number(2), right=Number(1))}
```

```
python -m miniml examples/valid_decision_tree.mml --stage opt
```

```text
3  SPLIT           0.2
4  INIT_MODEL      'DECISION_TREE', {'max_depth': 3}
```

`0.1 * 2` became `0.2`. `2 + 1` became `3`, an `int`, not `3.0`. Nothing
else in the list changed at all, the other six instructions are passed
through `_fold_instr` and come out byte-for-byte identical, which is
exactly what `test_optimizer_leaves_other_instructions_untouched` checks.

## Try it yourself

```
python -m miniml examples/valid_decision_tree.mml --stage ir
python -m miniml examples/valid_decision_tree.mml --stage opt
python -m pytest tests/test_ir_optimizer.py -v
```

All nine tests in that file pass, five for `generate_ir` and four for
`optimize`, covering everything walked through in this part and the last.

"""Optimizer (backend, phase 5).

Two passes over the IR:

1. Constant folding — arithmetic expressions in ``SPLIT`` and ``INIT_MODEL``
   arguments are evaluated to plain numbers. Whole numbers are kept as
   ``int`` so ``max_depth = 2 + 1`` becomes ``3``, not ``3.0``.
2. Redundant instruction removal — repeated ``FIT``, ``PREDICT`` and
   ``EVALUATE`` instructions (from repeated ``TRAIN`` / ``PREDICT`` /
   ``EVALUATE`` statements) are dropped, keeping only the first of each.
"""

from __future__ import annotations

from miniml.nodes import BinOp, Instr, Number, Op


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


def _fold_instr(instr: Instr) -> Instr:
    if instr.op is Op.SPLIT:
        (expr,) = instr.args
        return Instr(Op.SPLIT, (_normalize(_fold(expr)),))
    if instr.op is Op.INIT_MODEL:
        model_name, params = instr.args
        folded = {name: _normalize(_fold(expr)) for name, expr in params.items()}
        return Instr(Op.INIT_MODEL, (model_name, folded))
    return instr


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


def _normalize(value):
    """Turn whole floats (``3.0``) into ints (``3``) for clean codegen."""
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value

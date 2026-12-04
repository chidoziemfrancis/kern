"""Intermediate code generation (backend, phase 5).

Lowers a validated ``Program`` AST into a flat list of ``Instr`` objects.
The frontend guarantees the program is semantically valid before this stage
runs, so this is a straightforward walk over the statements.

If the program has no ``SPLIT`` statement, a default one is inserted using
``DEFAULT_TEST_SIZE`` so the generated code always splits the data before
training.
"""

from __future__ import annotations

from miniml.frontend.symbol_table import SymbolTable
from miniml.nodes import (
    DEFAULT_TEST_SIZE,
    DataStmt,
    EvaluateStmt,
    FeaturesStmt,
    Instr,
    ModelStmt,
    Op,
    PredictStmt,
    Program,
    SplitStmt,
    TargetStmt,
    TrainStmt,
)


def generate_ir(program: Program, table: SymbolTable) -> list[Instr]:
    """Lower a ``Program`` AST into a flat IR instruction list.

    ``table`` is accepted for interface compatibility with the CLI; the
    statements themselves carry everything this stage needs, including the
    original order (repeated TRAIN/PREDICT/EVALUATE reach the IR on purpose
    and are removed later by the optimizer).
    """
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

    split = next((i for i in ir if i.op is Op.SPLIT), None)
    if split is None:
        split = Instr(Op.SPLIT, (DEFAULT_TEST_SIZE,))
        ir.insert(_first(ir, Op.FIT, default=len(ir)), split)
    _move_after_data_ready(ir, split)
    return ir


DATA_OPS = (Op.LOAD_CSV, Op.SELECT_FEATURES, Op.SELECT_TARGET)


def _first(ir: list[Instr], op: Op, default: int) -> int:
    return next((i for i, instr in enumerate(ir) if instr.op is op), default)


def _move_after_data_ready(ir: list[Instr], split: Instr) -> None:
    """SPLIT needs X and y, so it must come after LOAD_CSV and both SELECTs.

    The semantic analyser allows SPLIT anywhere before TRAIN (even before
    DATA), so a SPLIT written early is moved down to just after the data is
    ready. Its position relative to FIT is unaffected, because TRAIN already
    requires DATA, FEATURES and TARGET.
    """
    ready = max((i for i, instr in enumerate(ir) if instr.op in DATA_OPS), default=-1)
    index = ir.index(split)
    if index < ready:
        ir.pop(index)
        ir.insert(ready, split)

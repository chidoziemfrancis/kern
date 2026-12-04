from miniml.backend.ir_gen import generate_ir
from miniml.backend.optimizer import optimize
from miniml.frontend.symbol_table import SymbolTable
from miniml.nodes import (
    BinOp,
    DataStmt,
    EvaluateStmt,
    FeaturesStmt,
    Instr,
    ModelStmt,
    Number,
    Op,
    PredictStmt,
    Program,
    SplitStmt,
    TargetStmt,
    TrainStmt,
)


# ---- intermediate code generation ----

def test_ir_gen_emits_instructions_in_order():
    program = Program([
        DataStmt("data.csv", line=1, col=1),
        FeaturesStmt(["a", "b"], line=2, col=1),
        TargetStmt("y", line=3, col=1),
        SplitStmt(Number(0.2), line=4, col=1),
        ModelStmt("DECISION_TREE", {"max_depth": BinOp("+", Number(2), Number(1))}, line=5, col=1),
        TrainStmt(line=6, col=1),
        PredictStmt(line=7, col=1),
        EvaluateStmt(line=8, col=1),
    ])
    ir = generate_ir(program, SymbolTable())

    assert [i.op for i in ir] == [
        Op.LOAD_CSV, Op.SELECT_FEATURES, Op.SELECT_TARGET, Op.SPLIT,
        Op.INIT_MODEL, Op.FIT, Op.PREDICT, Op.EVALUATE,
    ]
    assert ir[0].args == ("data.csv",)
    assert ir[1].args == (("a", "b"),)
    assert ir[2].args == ("y",)
    assert ir[4].args == ("DECISION_TREE", {"max_depth": BinOp("+", Number(2), Number(1))})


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


# ---- optimizer ----

def test_optimizer_folds_split_and_params():
    ir = [
        Instr(Op.SPLIT, (BinOp("*", Number(0.1), Number(2)),)),
        Instr(Op.INIT_MODEL, ("DECISION_TREE", {"max_depth": BinOp("+", Number(2), Number(1))})),
    ]
    optimized = optimize(ir)

    assert optimized[0].args == (0.2,)
    assert optimized[1].args == ("DECISION_TREE", {"max_depth": 3})


def test_optimizer_keeps_whole_numbers_as_int():
    ir = [Instr(Op.INIT_MODEL, ("DECISION_TREE", {"max_depth": BinOp("/", Number(6), Number(2))}))]
    optimized = optimize(ir)

    assert optimized[0].args[1]["max_depth"] == 3
    assert isinstance(optimized[0].args[1]["max_depth"], int)


def test_optimizer_removes_duplicate_actions():
    ir = [
        Instr(Op.FIT),
        Instr(Op.FIT),
        Instr(Op.PREDICT),
        Instr(Op.PREDICT),
        Instr(Op.EVALUATE),
        Instr(Op.EVALUATE),
    ]
    assert [i.op for i in optimize(ir)] == [Op.FIT, Op.PREDICT, Op.EVALUATE]


def test_optimizer_leaves_other_instructions_untouched():
    ir = [
        Instr(Op.LOAD_CSV, ("d.csv",)),
        Instr(Op.FIT),
        Instr(Op.PREDICT),
        Instr(Op.EVALUATE),
    ]
    assert optimize(ir) == ir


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


def test_ir_gen_keeps_split_written_after_data():
    program = Program([
        DataStmt("data.csv"), FeaturesStmt(["a"]), TargetStmt("y"),
        ModelStmt("DECISION_TREE"), SplitStmt(Number(0.3)), TrainStmt(),
    ])
    assert [i.op for i in generate_ir(program, SymbolTable())][3:5] == [Op.INIT_MODEL, Op.SPLIT]

"""Checks on the shared contract (nodes.py and errors.py)."""

from miniml.errors import CompilerError, LexError, ParseError, SemanticError
from miniml.nodes import (
    SUPPORTED_MODELS, BinOp, Instr, ModelStmt, Number, Op, Program, TargetStmt,
)


def test_ast_nodes_can_be_built_by_hand():
    prog = Program([
        TargetStmt("performance", line=4, col=1),
        ModelStmt("DECISION_TREE", {"max_depth": BinOp("+", Number(2), Number(1))}),
    ])
    assert prog.statements[0].name == "performance"
    assert prog.statements[0].line == 4
    assert prog.statements[1].params["max_depth"].op == "+"


def test_positions_default_to_zero():
    assert (Number(1).line, Number(1).col) == (0, 0)


def test_model_params_default_to_empty():
    assert ModelStmt("DECISION_TREE").params == {}


def test_supported_models():
    assert set(SUPPORTED_MODELS) == {"DECISION_TREE", "LOGISTIC_REGRESSION"}


def test_instr_prints_readably():
    assert str(Instr(Op.LOAD_CSV, ("x.csv",))) == "LOAD_CSV        'x.csv'"
    assert str(Instr(Op.FIT)).strip() == "FIT"


def test_errors_report_stage_and_position():
    assert str(ParseError("expected END", 7, 1)) == "Syntax error at line 7, column 1: expected END"
    assert str(LexError("bad character '@'", 2, 5)).startswith("Lexical error at line 2")
    assert str(SemanticError("no TARGET")) == "Semantic error: no TARGET"


def test_all_errors_share_a_base_class():
    assert all(issubclass(e, CompilerError) for e in (LexError, ParseError, SemanticError))

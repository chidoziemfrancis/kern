from pathlib import Path

import pytest

from miniml.errors import ParseError
from miniml.frontend.ast_printer import format_ast
from miniml.frontend.lexer import tokenize
from miniml.frontend.parser import parse
from miniml.nodes import (
    BinOp, DataStmt, EvaluateStmt, FeaturesStmt, ModelStmt, Number, PredictStmt,
    Program, SplitStmt, TargetStmt, TrainStmt,
)

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def p(src):
    return parse(tokenize(src))


def body(*lines):
    return p("START\n" + "\n".join(lines) + "\nEND\n").statements


def stmt(line):
    return body(line)[0]


def syntax_error(src):
    with pytest.raises(ParseError) as err:
        p(src)
    return err.value


# ---- valid programs ----

def test_empty_program():
    assert p("START\nEND").statements == []


def test_full_program_statement_types():
    prog = p((EXAMPLES / "valid_decision_tree.mml").read_text())
    assert [type(s) for s in prog.statements] == [
        DataStmt, FeaturesStmt, TargetStmt, SplitStmt, ModelStmt,
        TrainStmt, PredictStmt, EvaluateStmt,
    ]


def test_blank_lines_and_comments_allowed():
    src = "# header\n\nSTART\n\n# note\nTRAIN\n\n\nEND\n\n"
    assert [type(s) for s in p(src).statements] == [TrainStmt]


def test_data():
    assert stmt('DATA "a.csv"').path == "a.csv"


def test_features():
    assert stmt("FEATURES a, b, c").names == ["a", "b", "c"]


def test_target():
    assert stmt("TARGET performance").name == "performance"


def test_model_without_params():
    model = stmt("MODEL LOGISTIC_REGRESSION")
    assert (model.name, model.params) == ("LOGISTIC_REGRESSION", {})


def test_model_with_params():
    model = stmt("MODEL DECISION_TREE (max_depth = 3, min_samples_split = 4)")
    assert {k: v.value for k, v in model.params.items()} == {
        "max_depth": 3, "min_samples_split": 4,
    }


def test_positions_recorded():
    model = body("TRAIN", "  MODEL X")[1]
    assert (model.line, model.col) == (3, 3)


# ---- expressions ----

def test_integers_and_decimals():
    assert stmt("SPLIT 2").test_size.value == 2
    assert isinstance(stmt("SPLIT 2").test_size.value, int)
    assert stmt("SPLIT 0.25").test_size.value == 0.25


def test_precedence():
    e = stmt("SPLIT 1 + 2 * 3").test_size
    assert (e.op, e.left.value, e.right.op) == ("+", 1, "*")


def test_left_associative():
    e = stmt("SPLIT 8 - 2 - 1").test_size
    assert (e.op, e.left.op, e.right.value) == ("-", "-", 1)


def test_parentheses():
    e = stmt("SPLIT (1 + 2) * 3").test_size
    assert (e.op, e.left.op, e.right.value) == ("*", "+", 3)


# ---- syntax errors ----

@pytest.mark.parametrize("src,line,col,message", [
    ("DATA \"a.csv\"\nEND", 1, 1, "expected START at the beginning of the program, found 'DATA'"),
    ("START\nTRAIN", 2, 6, "expected END at the end of the program, found end of file"),
    ("START\nEND\nTRAIN", 3, 1, "expected nothing after END, found 'TRAIN'"),
    ("START TRAIN\nEND", 1, 7, "expected end of line, found 'TRAIN'"),
    ("START\nTRAIN PREDICT\nEND", 2, 7, "expected end of line, found 'PREDICT'"),
    ("START\nhello\nEND", 2, 1, "expected a statement"),
    ("START\nDATA students\nEND", 2, 6, "expected a file name in double quotes, found 'students'"),
    ("START\nFEATURES\nEND", 2, 9, "expected a feature name, found end of line"),
    ("START\nFEATURES a,\nEND", 2, 12, "expected a feature name after ','"),
    ("START\nTARGET \"y\"\nEND", 2, 8, "expected a target column name"),
    ("START\nMODEL\nEND", 2, 6, "expected a model name"),
    ("START\nMODEL X (depth 3)\nEND", 2, 16, "expected '=' after 'depth'"),
    ("START\nMODEL X (depth = 3\nEND", 2, 19, "expected ')' or ','"),
    ("START\nMODEL X (d = 1, d = 2)\nEND", 2, 17, "duplicate parameter 'd'"),
    ("START\nSPLIT\nEND", 2, 6, "expected a number or '('"),
    ("START\nSPLIT (1 + 2\nEND", 2, 13, "expected ')'"),
    ("START\nSPLIT 1 +\nEND", 2, 10, "expected a number or '('"),
])
def test_syntax_errors(src, line, col, message):
    err = syntax_error(src)
    assert (err.line, err.col) == (line, col)
    assert message in err.message


# ---- examples and AST printer ----

def test_missing_start_example():
    err = syntax_error((EXAMPLES / "err_missing_start.mml").read_text())
    assert "expected START" in err.message


@pytest.mark.parametrize("name", [
    "valid_decision_tree.mml", "valid_logistic.mml", "err_undeclared_target.mml",
    "err_unsupported_model.mml", "err_missing_csv.mml",
])
def test_syntactically_valid_examples(name):
    assert isinstance(p((EXAMPLES / name).read_text()), Program)


def test_format_ast():
    tree = format_ast(p("START\nSPLIT 0.1 * 2\nMODEL X (depth = 3)\nTRAIN\nEND"))
    assert tree == "\n".join([
        "Program",
        "├── SplitStmt",
        "│   └── test_size = BinOp '*'",
        "│       ├── Number 0.1",
        "│       └── Number 2",
        "├── ModelStmt  name='X'",
        "│   └── depth = Number 3",
        "└── TrainStmt",
    ])

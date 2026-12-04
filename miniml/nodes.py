"""Shared contract between the frontend and the backend.

The frontend (lexer -> parser -> semantic analysis) produces a `Program` AST.
The backend (IR generation -> optimizer -> code generation) consumes it.

Change this file only after agreeing with the other half of the team.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Union

# Models the language supports: MiniML name -> (import module, class name).
SUPPORTED_MODELS: dict[str, tuple[str, str]] = {
    "DECISION_TREE": ("sklearn.tree", "DecisionTreeClassifier"),
    "LOGISTIC_REGRESSION": ("sklearn.linear_model", "LogisticRegression"),
}

# Test-set fraction used when the program has no SPLIT statement.
DEFAULT_TEST_SIZE = 0.2


# --------------------------------------------------------------------------
# AST
# --------------------------------------------------------------------------
# Every node carries its source position for error messages. Position fields
# are keyword-only with defaults, so hand-built ASTs (e.g. in backend tests)
# stay short:
#     TargetStmt("performance")                   # line/col default to 0
#     TargetStmt("performance", line=4, col=8)


@dataclass(kw_only=True)
class Node:
    line: int = 0
    col: int = 0


# ---- expressions (used in SPLIT and MODEL parameters) ----

@dataclass
class Number(Node):
    value: float


@dataclass
class BinOp(Node):
    op: str  # one of "+", "-", "*", "/"
    left: Expr
    right: Expr


Expr = Union[Number, BinOp]


# ---- statements ----

@dataclass
class DataStmt(Node):
    path: str  # DATA "students.csv"


@dataclass
class FeaturesStmt(Node):
    names: list[str]  # FEATURES attendance, reading_hours


@dataclass
class TargetStmt(Node):
    name: str  # TARGET performance


@dataclass
class SplitStmt(Node):
    test_size: Expr  # SPLIT 0.1 * 2


@dataclass
class ModelStmt(Node):
    name: str  # MODEL DECISION_TREE (max_depth = 2 + 1)
    params: dict[str, Expr] = field(default_factory=dict)


@dataclass
class TrainStmt(Node):
    pass


@dataclass
class PredictStmt(Node):
    pass


@dataclass
class EvaluateStmt(Node):
    pass


Statement = Union[
    DataStmt, FeaturesStmt, TargetStmt, SplitStmt, ModelStmt,
    TrainStmt, PredictStmt, EvaluateStmt,
]


@dataclass
class Program(Node):
    statements: list[Statement]


# --------------------------------------------------------------------------
# Intermediate representation (IR)
# --------------------------------------------------------------------------
# A flat, ordered list of `Instr`, one simple step each. Before optimization,
# args may still contain `Expr` nodes; after constant folding they hold plain
# Python values (str, float, tuple, dict).


class Op(Enum):
    LOAD_CSV = auto()         # args: (path: str,)
    SELECT_FEATURES = auto()  # args: (names: tuple[str, ...],)
    SELECT_TARGET = auto()    # args: (name: str,)
    SPLIT = auto()            # args: (test_size: float | Expr,)
    INIT_MODEL = auto()       # args: (model_name: str, params: dict[str, float | Expr])
    FIT = auto()              # args: ()
    PREDICT = auto()          # args: ()
    EVALUATE = auto()         # args: ()


@dataclass(frozen=True)
class Instr:
    op: Op
    args: tuple = ()

    def __str__(self) -> str:
        rendered = ", ".join(repr(a) for a in self.args)
        return f"{self.op.name:<16}{rendered}"

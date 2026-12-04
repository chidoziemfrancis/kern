"""AST and IR shared by the frontend and backend."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Union

SUPPORTED_MODELS: dict[str, tuple[str, str]] = {
    "DECISION_TREE": ("sklearn.tree", "DecisionTreeClassifier"),
    "LOGISTIC_REGRESSION": ("sklearn.linear_model", "LogisticRegression"),
}

DEFAULT_TEST_SIZE = 0.2


# ---- AST ----

@dataclass(kw_only=True)
class Node:
    line: int = 0
    col: int = 0


@dataclass
class Number(Node):
    value: float


@dataclass
class BinOp(Node):
    op: str
    left: Expr
    right: Expr


Expr = Union[Number, BinOp]


@dataclass
class DataStmt(Node):
    path: str


@dataclass
class FeaturesStmt(Node):
    names: list[str]


@dataclass
class TargetStmt(Node):
    name: str


@dataclass
class SplitStmt(Node):
    test_size: Expr


@dataclass
class ModelStmt(Node):
    name: str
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


# ---- IR ----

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

    def __str__(self) -> str:
        rendered = ", ".join(repr(a) for a in self.args)
        return f"{self.op.name:<16}{rendered}"

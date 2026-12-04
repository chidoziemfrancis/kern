from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    # keywords
    START = auto()
    END = auto()
    DATA = auto()
    FEATURES = auto()
    TARGET = auto()
    SPLIT = auto()
    MODEL = auto()
    TRAIN = auto()
    PREDICT = auto()
    EVALUATE = auto()
    # literals
    IDENT = auto()
    STRING = auto()
    NUMBER = auto()
    # operators
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    EQUALS = auto()
    # separators
    COMMA = auto()
    LPAREN = auto()
    RPAREN = auto()
    NEWLINE = auto()
    EOF = auto()


KEYWORDS = {
    t.name: t
    for t in (
        TokenType.START, TokenType.END, TokenType.DATA, TokenType.FEATURES,
        TokenType.TARGET, TokenType.SPLIT, TokenType.MODEL, TokenType.TRAIN,
        TokenType.PREDICT, TokenType.EVALUATE,
    )
}


@dataclass(frozen=True)
class Token:
    type: TokenType
    lexeme: str
    line: int
    col: int

    def __str__(self) -> str:
        return f"{self.line:>3}:{self.col:<3} {self.type.name:<10} {self.lexeme!r}"

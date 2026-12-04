"""Compiler error types.

Every stage raises one of these (never a bare Exception), so the driver can
report the stage, line and column the same way for every error:

    Syntax error at line 1, column 1: expected START, found DATA
"""


class CompilerError(Exception):
    stage = "compile"

    def __init__(self, message: str, line: int = 0, col: int = 0):
        super().__init__(message)
        self.message = message
        self.line = line
        self.col = col

    def __str__(self) -> str:
        where = f" at line {self.line}, column {self.col}" if self.line else ""
        return f"{self.stage.capitalize()} error{where}: {self.message}"


class LexError(CompilerError):
    """Invalid character or malformed token (e.g. `@`, unterminated string)."""
    stage = "lexical"


class ParseError(CompilerError):
    """Tokens do not follow the grammar (e.g. missing START)."""
    stage = "syntax"


class SemanticError(CompilerError):
    """Grammatically valid but meaningless (e.g. TRAIN with no TARGET)."""
    stage = "semantic"


class MiniMLRuntimeError(CompilerError):
    """The generated program failed while running (e.g. CSV file missing)."""
    stage = "runtime"

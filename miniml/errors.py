"""Compiler error types, one per stage."""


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
    stage = "lexical"


class ParseError(CompilerError):
    stage = "syntax"


class SemanticError(CompilerError):
    stage = "semantic"


class MiniMLRuntimeError(CompilerError):
    stage = "runtime"

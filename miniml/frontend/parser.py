import sys

from miniml.errors import CompilerError, ParseError
from miniml.frontend.tokens import Token, TokenType as T
from miniml.nodes import (
    BinOp, DataStmt, EvaluateStmt, Expr, FeaturesStmt, ModelStmt, Number,
    PredictStmt, Program, SplitStmt, Statement, TargetStmt, TrainStmt,
)


def describe(token: Token) -> str:
    if token.type is T.EOF:
        return "end of file"
    if token.type is T.NEWLINE:
        return "end of line"
    if token.type is T.STRING:
        return f'string "{token.lexeme}"'
    return f"'{token.lexeme}'"


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    # ---- helpers ----

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def check(self, *types: T) -> bool:
        return self.peek().type in types

    def advance(self) -> Token:
        token = self.peek()
        if token.type is not T.EOF:
            self.pos += 1
        return token

    def expect(self, type_: T, what: str) -> Token:
        if self.check(type_):
            return self.advance()
        raise self.error(f"expected {what}")

    def error(self, message: str) -> ParseError:
        token = self.peek()
        return ParseError(f"{message}, found {describe(token)}", token.line, token.col)

    def skip_newlines(self) -> None:
        while self.check(T.NEWLINE):
            self.advance()

    def end_of_line(self) -> None:
        if not self.check(T.EOF):
            self.expect(T.NEWLINE, "end of line")
            self.skip_newlines()

    # ---- program ----

    def parse_program(self) -> Program:
        self.skip_newlines()
        start = self.expect(T.START, "START at the beginning of the program")
        self.end_of_line()

        statements: list[Statement] = []
        while not self.check(T.END, T.EOF):
            statements.append(self.parse_statement())
            self.end_of_line()

        self.expect(T.END, "END at the end of the program")
        self.skip_newlines()
        self.expect(T.EOF, "nothing after END")
        return Program(statements, line=start.line, col=start.col)

    def parse_statement(self) -> Statement:
        rules = {
            T.DATA: self.parse_data,
            T.FEATURES: self.parse_features,
            T.TARGET: self.parse_target,
            T.SPLIT: self.parse_split,
            T.MODEL: self.parse_model,
            T.TRAIN: lambda: TrainStmt(**self.position(self.advance())),
            T.PREDICT: lambda: PredictStmt(**self.position(self.advance())),
            T.EVALUATE: lambda: EvaluateStmt(**self.position(self.advance())),
        }
        rule = rules.get(self.peek().type)
        if rule is None:
            raise self.error(
                "expected a statement (DATA, FEATURES, TARGET, SPLIT, MODEL, "
                "TRAIN, PREDICT or EVALUATE)"
            )
        return rule()

    @staticmethod
    def position(token: Token) -> dict:
        return {"line": token.line, "col": token.col}

    # ---- statements ----

    def parse_data(self) -> DataStmt:
        keyword = self.advance()
        path = self.expect(T.STRING, "a file name in double quotes")
        return DataStmt(path.lexeme, **self.position(keyword))

    def parse_features(self) -> FeaturesStmt:
        keyword = self.advance()
        names = [self.expect(T.IDENT, "a feature name").lexeme]
        while self.check(T.COMMA):
            self.advance()
            names.append(self.expect(T.IDENT, "a feature name after ','").lexeme)
        return FeaturesStmt(names, **self.position(keyword))

    def parse_target(self) -> TargetStmt:
        keyword = self.advance()
        name = self.expect(T.IDENT, "a target column name")
        return TargetStmt(name.lexeme, **self.position(keyword))

    def parse_split(self) -> SplitStmt:
        keyword = self.advance()
        return SplitStmt(self.parse_expr(), **self.position(keyword))

    def parse_model(self) -> ModelStmt:
        keyword = self.advance()
        name = self.expect(T.IDENT, "a model name")
        params: dict[str, Expr] = {}
        if self.check(T.LPAREN):
            self.advance()
            self.parse_param(params)
            while self.check(T.COMMA):
                self.advance()
                self.parse_param(params)
            self.expect(T.RPAREN, "')' or ','")
        return ModelStmt(name.lexeme, params, **self.position(keyword))

    def parse_param(self, params: dict[str, Expr]) -> None:
        name = self.expect(T.IDENT, "a parameter name")
        if name.lexeme in params:
            raise ParseError(f"duplicate parameter '{name.lexeme}'", name.line, name.col)
        self.expect(T.EQUALS, f"'=' after '{name.lexeme}'")
        params[name.lexeme] = self.parse_expr()

    # ---- expressions ----

    def parse_expr(self) -> Expr:
        left = self.parse_term()
        while self.check(T.PLUS, T.MINUS):
            op = self.advance()
            left = BinOp(op.lexeme, left, self.parse_term(), **self.position(op))
        return left

    def parse_term(self) -> Expr:
        left = self.parse_factor()
        while self.check(T.STAR, T.SLASH):
            op = self.advance()
            left = BinOp(op.lexeme, left, self.parse_factor(), **self.position(op))
        return left

    def parse_factor(self) -> Expr:
        if self.check(T.NUMBER):
            token = self.advance()
            value = float(token.lexeme) if "." in token.lexeme else int(token.lexeme)
            return Number(value, **self.position(token))
        if self.check(T.LPAREN):
            self.advance()
            expr = self.parse_expr()
            self.expect(T.RPAREN, "')'")
            return expr
        raise self.error("expected a number or '('")


def parse(tokens: list[Token]) -> Program:
    return Parser(tokens).parse_program()


def main(argv: list[str]) -> int:
    from miniml.frontend.ast_printer import format_ast
    from miniml.frontend.lexer import tokenize

    if len(argv) != 1:
        print("usage: python -m miniml.frontend.parser <file.mml>", file=sys.stderr)
        return 2
    try:
        program = parse(tokenize(open(argv[0]).read()))
    except CompilerError as e:
        print(e, file=sys.stderr)
        return 1
    print(format_ast(program))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

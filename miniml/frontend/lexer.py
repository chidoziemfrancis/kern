import re
import sys

from miniml.errors import LexError
from miniml.frontend.tokens import KEYWORDS, Token, TokenType

TOKEN_SPEC = [
    ("NUMBER", r"\d+(?:\.\d+)?"),
    ("STRING", r'"[^"\n]*"'),
    ("UNTERMINATED", r'"[^"\n]*'),
    ("IDENT", r"[A-Za-z][A-Za-z0-9_]*"),
    ("PLUS", r"\+"),
    ("MINUS", r"-"),
    ("STAR", r"\*"),
    ("SLASH", r"/"),
    ("EQUALS", r"="),
    ("COMMA", r","),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("NEWLINE", r"\n"),
    ("SKIP", r"[ \t\r]+"),
    ("COMMENT", r"#[^\n]*"),
    ("ERROR", r"."),
]

MASTER = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC))


def tokenize(source: str) -> list[Token]:
    tokens: list[Token] = []
    line, line_start = 1, 0

    for match in MASTER.finditer(source):
        kind, text = match.lastgroup, match.group()
        col = match.start() - line_start + 1

        if kind in ("SKIP", "COMMENT"):
            continue
        if kind == "ERROR":
            raise LexError(f"unexpected character {text!r}", line, col)
        if kind == "UNTERMINATED":
            raise LexError("unterminated string", line, col)

        if kind == "NEWLINE":
            tokens.append(Token(TokenType.NEWLINE, "\n", line, col))
            line, line_start = line + 1, match.end()
        elif kind == "IDENT":
            tokens.append(Token(KEYWORDS.get(text, TokenType.IDENT), text, line, col))
        elif kind == "STRING":
            tokens.append(Token(TokenType.STRING, text[1:-1], line, col))
        else:
            tokens.append(Token(TokenType[kind], text, line, col))

    tokens.append(Token(TokenType.EOF, "", line, len(source) - line_start + 1))
    return tokens


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python -m miniml.frontend.lexer <file.mml>", file=sys.stderr)
        return 2
    try:
        tokens = tokenize(open(argv[0]).read())
    except LexError as e:
        print(e, file=sys.stderr)
        return 1
    print(format_tokens(tokens))
    return 0


def format_tokens(tokens: list[Token]) -> str:
    return "\n".join([f"{'POS':<7} {'TYPE':<10} LEXEME"] + [str(t) for t in tokens])


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

from pathlib import Path

import pytest

from miniml.errors import LexError
from miniml.frontend.lexer import tokenize
from miniml.frontend.tokens import TokenType as T

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def types(src):
    return [t.type for t in tokenize(src) if t.type is not T.NEWLINE]


def test_keywords():
    assert types("START TRAIN PREDICT EVALUATE END") == [
        T.START, T.TRAIN, T.PREDICT, T.EVALUATE, T.END, T.EOF,
    ]


def test_keywords_are_case_sensitive():
    assert types("start") == [T.IDENT, T.EOF]


def test_identifiers_and_separators():
    assert types("FEATURES attendance, reading_hours") == [
        T.FEATURES, T.IDENT, T.COMMA, T.IDENT, T.EOF,
    ]


def test_string_value_has_no_quotes():
    tok = tokenize('DATA "data/students.csv"')[1]
    assert (tok.type, tok.lexeme) == (T.STRING, "data/students.csv")


def test_numbers():
    toks = tokenize("2 0.25")
    assert [(t.type, t.lexeme) for t in toks[:2]] == [(T.NUMBER, "2"), (T.NUMBER, "0.25")]


def test_operators():
    assert types("+ - * / =") == [T.PLUS, T.MINUS, T.STAR, T.SLASH, T.EQUALS, T.EOF]


def test_model_with_params():
    assert types("MODEL DECISION_TREE (max_depth = 2 + 1)") == [
        T.MODEL, T.IDENT, T.LPAREN, T.IDENT, T.EQUALS,
        T.NUMBER, T.PLUS, T.NUMBER, T.RPAREN, T.EOF,
    ]


def test_comments_and_whitespace_are_skipped():
    assert types("  TRAIN\t# fit the model") == [T.TRAIN, T.EOF]


def test_newlines_are_tokens():
    assert [t.type for t in tokenize("START\nEND")] == [T.START, T.NEWLINE, T.END, T.EOF]


def test_windows_line_endings():
    assert types("START\r\nEND\r\n") == [T.START, T.END, T.EOF]


def test_positions():
    tok = tokenize("START\n  TRAIN")[2]
    assert (tok.line, tok.col) == (2, 3)


def test_ends_with_eof():
    assert tokenize("")[-1].type is T.EOF


@pytest.mark.parametrize("src,line,col", [
    ("TRAIN @", 1, 7),
    ("START\nSPLIT 0.2 % 3", 2, 11),
    ("SPLIT .5", 1, 7),
])
def test_unexpected_character(src, line, col):
    with pytest.raises(LexError) as err:
        tokenize(src)
    assert (err.value.line, err.value.col) == (line, col)


def test_unterminated_string():
    with pytest.raises(LexError, match="unterminated string"):
        tokenize('DATA "oops\nTRAIN')


@pytest.mark.parametrize("path", sorted(EXAMPLES.glob("*.mml")), ids=lambda p: p.name)
def test_all_examples_tokenize(path):
    assert tokenize(path.read_text())[-1].type is T.EOF

## Before you can parse anything

A source file is just a string of characters. Before a parser can check
whether a program is grammatically valid, something has to answer a more
basic question: where does one "word" end and the next begin? Take this
line from a MiniML program:

```text
MODEL DECISION_TREE (max_depth = 2 + 1)
```

To a computer, that's 40 characters in a row, with no built-in idea of
"keyword" or "number." The lexer's job is to turn that row of characters
into a row of *tokens*, each one a small, labelled chunk the parser can
reason about:

![A MiniML source line broken into its tokens, keyword, identifiers, separators, an operator, and numbers, each shown as a labelled box, ending in an EOF token](/images/lexer-tokens.png)

Let's build one.

## Step 1: define what a token is

A token needs four things: what kind it is, its literal text, and where in
the file it came from. In `miniml/frontend/tokens.py`:

```python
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


@dataclass(frozen=True)
class Token:
    type: TokenType
    lexeme: str
    line: int
    col: int
```

`auto()` just assigns each member an increasing integer; we never look at
the number, only the name, so it doesn't matter what it is. `Token` is
`frozen` because once the lexer produces one, nothing downstream should be
able to mutate it.

One more piece: a lookup table from keyword spelling to its `TokenType`,
so `"START"` maps to `TokenType.START` and so on:

```python
KEYWORDS = {
    t.name: t
    for t in (
        TokenType.START, TokenType.END, TokenType.DATA, TokenType.FEATURES,
        TokenType.TARGET, TokenType.SPLIT, TokenType.MODEL, TokenType.TRAIN,
        TokenType.PREDICT, TokenType.EVALUATE,
    )
}
```

We'll see why this is a dictionary, and not its own regex pattern, in a
moment.

## Step 2: one regular expression per kind of token

Instead of writing a hand-rolled loop that inspects each character,
MiniML's lexer gives every kind of token its own small regular expression,
as a list of `(name, pattern)` pairs:

```python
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
```

Notice there's no pattern for `START`, `TRAIN`, or any other keyword.
Keywords are spelled exactly like identifiers, so giving them their own
pattern invites a classic bug: a pattern for `END` would happily match the
first three letters of `ENDING`, slicing a perfectly good identifier in
two. Instead, every keyword-shaped word matches `IDENT` first, and gets
reclassified afterwards, by looking it up in `KEYWORDS`.

**Order matters here.** `NUMBER` is checked before the catch-all `ERROR`
pattern, so a digit is recognised as a number rather than falling through.
`STRING` is checked before `UNTERMINATED`, so a properly closed string
wins over the "it started with a quote but never closed" case. Put them
in the wrong order and the wrong rule fires first.

## Step 3: one pattern to rule them all

Python's `re` module lets you join separate patterns into one, using named
groups, and ask which one matched:

```python
MASTER = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC))
```

That line builds a single regular expression that looks, roughly, like:

```text
(?P<NUMBER>\d+(?:\.\d+)?)|(?P<STRING>"[^"\n]*")|(?P<UNTERMINATED>"[^"\n]*)|...
```

Python's regex engine always tries alternatives left to right and takes
the first one that matches at the current position, which is exactly why
the order in `TOKEN_SPEC` matters: it's the order of alternatives in
`MASTER`.

## Step 4: walk the source, once

With one pattern that knows every token shape, scanning the whole file is
a single loop:

```python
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
```

`re.finditer` walks the source left to right, and `match.lastgroup` tells
you which named group fired, in other words, which kind of token you just
found. From there it's a dispatch on `kind`:

- **`SKIP` and `COMMENT`** produce nothing. Whitespace and `#` comments
  are real matches, they just don't become tokens.
- **`ERROR`** means no real pattern matched this character at all (the
  catch-all `.` only fires when everything above it failed), so the lexer
  stops right there with a precise error.
- **`UNTERMINATED`** is a string that opened with `"` but never found a
  closing one before the line ended. Same treatment: stop, report it.
- **`NEWLINE`** becomes a real token (more on why below), and also resets
  `line`/`line_start`, which is how every later token's column is counted
  from the start of *its own* line, not the start of the file.
- **`IDENT`** is where the keyword trick happens:
  `KEYWORDS.get(text, TokenType.IDENT)` returns the keyword's type if
  `text` is one of the ten keyword spellings, and falls back to
  `TokenType.IDENT` otherwise. One line does the entire keyword/identifier
  split.
- **`STRING`** strips the surrounding quotes with `text[1:-1]`, so a token
  for `"data/students.csv"` carries the text `data/students.csv`, not the
  quotes. Nothing downstream has to strip them again.
- Everything else (`NUMBER`, `PLUS`, `COMMA`, `LPAREN`, ...) becomes a
  token of the matching `TokenType`, found by name with `TokenType[kind]`.

Finally, after the loop, one `EOF` token is appended at the real end
position. The parser never has to special-case "ran out of tokens",
reading one more token always works, it's just `EOF`.

## Why newlines are tokens

Most lexers treat whitespace as something to skip, full stop. MiniML's
doesn't, because its grammar is one statement per line: `NEWLINE` is how
the parser (which we'll build next) knows a statement ended. Skip
newlines the way `SKIP` skips spaces, and the parser would have no way to
tell `DATA "a.csv" FEATURES x` was meant to be two separate statements
rather than one malformed one.

## What errors look like

Because `ERROR` and `UNTERMINATED` carry `line` and `col` from the match
that triggered them, the lexer's errors point at an exact character:

```text
TRAIN @
Lexical error at line 1, column 7: unexpected character '@'

SPLIT .5
Lexical error at line 1, column 7: unexpected character '.'

DATA "oops
Lexical error at line 1, column 6: unterminated string
```

That middle one surprises people the first time: why does `.5` fail? Look
back at the `NUMBER` pattern, `\d+(?:\.\d+)?`, it requires a digit
*first*. A bare `.` can't start a number, so the `.` falls all the way
through to `ERROR`. Write `0.5` instead, and it lexes fine. That's a
grammar decision, made inside a single regular expression.

## Try it yourself

```
python -m miniml.frontend.lexer examples/valid_decision_tree.mml
```

runs exactly the `tokenize()` function above on a real program and prints
every token it produced, position, type, and lexeme. Feed it one of the
broken example files and you'll see the exact errors above. The lexer has
22 tests covering these rules: keyword versus identifier, string
handling, number formats, and every error case.

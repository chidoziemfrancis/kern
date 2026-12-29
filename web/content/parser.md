## Why a flat list of tokens isn't enough

The lexer produces a flat list: `MODEL`, `IDENT`, `(`, `IDENT`, `=`,
`NUMBER`, `+`, `NUMBER`, `)`. Flat is fine for checking "do these tokens
appear in a legal order," which is what the grammar from the last part
describes, but it's useless for anything that comes after. Semantic
analysis needs to ask "what's the model's name" and "what are its
parameters" as direct questions, not as positions sixteen tokens in. So
the parser's job is to consume that flat list once, check it against the
grammar, and build a tree, the Abstract Syntax Tree, shaped like the
program actually means.

## Recursive descent: one function per rule

MiniML's parser (`miniml/frontend/parser.py`) uses the simplest strategy
there is: for every rule in the grammar, write one method with the same
name, and have it consume exactly the tokens that rule describes.

| Grammar rule | Parser method |
|---|---|
| `program` | `parse_program` |
| `statement` | `parse_statement` |
| `data_stmt` | `parse_data` |
| `features_stmt` | `parse_features` |
| `target_stmt` | `parse_target` |
| `split_stmt` | `parse_split` |
| `model_stmt`, `param` | `parse_model`, `parse_param` |
| `expr`, `term`, `factor` | `parse_expr`, `parse_term`, `parse_factor` |

"Recursive" because these methods call each other, `parse_statement` calls
`parse_model`, which calls `parse_param`, which calls `parse_expr`, which
calls `parse_term`, and so on, exactly mirroring how the grammar rules
refer to each other. "Descent" because you start at the top rule
(`program`) and work your way down into smaller and smaller pieces.

## Four helpers that do all the bookkeeping

Before any of the grammar rules, the parser needs a handful of small
methods to move through the token list and complain clearly when
something's wrong:

```python
class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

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
```

`peek` looks at the current token without consuming it. `check` asks "is
the current token one of these types," used constantly to decide which
rule applies. `advance` consumes and returns the current token (and
refuses to walk past `EOF`, so a bug elsewhere can't run the parser off
the end of the list). `expect` is `advance`, but only if the token is the
right type, otherwise it raises a `ParseError` that says exactly what was
expected.

Every one of the real grammar rules below is written entirely in terms of
these four methods.

## The top of the tree: a program

```python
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
```

This is `program = { NL } , "START" , NL , { statement , NL } , "END" , { NL } ;`
from the grammar, almost word for word. `skip_newlines` eats any number of
blank lines (the `{ NL }` parts); the `while` loop is the `{ statement , NL }`
repetition, running until it sees `END` or runs out of tokens. That last
line, `self.expect(T.EOF, "nothing after END")`, is easy to miss but
matters: without it, a stray extra line after `END` would just be silently
ignored instead of rejected.

## Choosing a rule: a dispatch table

```python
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
```

This dictionary *is* the `statement = data_stmt | features_stmt | ... |
"EVALUATE"` rule from the last part, just written as code instead of
EBNF: look at the current token's type, pick the matching rule, call it.
The parser never has to backtrack or guess, the first token of any
statement is always its keyword, so one lookup is enough to know which of
the eight shapes is coming. `TRAIN`, `PREDICT`, and `EVALUATE` get a short
lambda instead of their own method, since there's nothing to them beyond
the keyword itself.

## A statement with real structure: MODEL

```python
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
```

Look back at the railroad diagram from the grammar chapter: `MODEL` is
followed by an identifier, then *optionally* a parenthesised,
comma-separated list of parameters. `if self.check(T.LPAREN):` is that
"optionally", written directly: if there's no `(`, this whole block is
skipped and `params` stays empty, exactly the bypass arc in the diagram.
Inside, `parse_param` is called once, then again for every `,` the parser
finds, that's the repetition arc looping back. And because `params` is an
ordinary dictionary, catching `max_depth` written twice is just a
dictionary membership check, no extra grammar needed for something the
grammar was never meant to express.

## Expressions, and why the nesting matters

```python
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
```

Trace `1 + 2 * 3` through these three methods: `parse_expr` calls
`parse_term` first, which calls `parse_factor` and gets `1`, then checks
for `*`/`/`, finds `+` instead, so `term` returns just `1` straight away.
Back in `parse_expr`, it sees the `+`, so it calls `parse_term` *again*
for the right-hand side, and this time `parse_term` sees `2`, then `*`,
then consumes `3` as well, before returning. The `+` only ever gets handed
a complete `2 * 3` as its right side, never just `2`:

![AST for 1 + 2 * 3: a BinOp '+' node whose left child is Number 1 and whose right child is a BinOp '*' node with children Number 2 and Number 3, because term sits below expr in the grammar](/images/precedence-tree.png)

No precedence table, no special-casing `*` as "stronger" than `+`,
anywhere in the code. The correct precedence falls out entirely from
which method calls which. We'll dig further into this, including why
`8 - 2 - 1` means `(8 - 2) - 1` and not the other way round, in the next
part.

One more detail worth noticing: `float(token.lexeme) if "." in
token.lexeme else int(token.lexeme)`. A number written as `2` becomes a
Python `int`; written as `0.2`, it becomes a `float`. That distinction
survives all the way to code generation, because scikit-learn's
`max_depth` setting insists on a whole number, `3`, not `3.0`.

## When a program doesn't parse

Because `expect` always raises through `error`, which reads the current
token's exact line and column, every syntax error points at a specific
place:

```text
no START
Syntax error at line 2, column 1: expected START at the beginning of the
program, found 'DATA'

two statements on one line
Syntax error at ...: expected end of line, found 'PREDICT'

DATA students
Syntax error at ...: expected a file name in double quotes, found 'students'

MODEL X (depth 3)
Syntax error at ...: expected '=' after 'depth', found '3'

MODEL X (d = 1, d = 2)
Syntax error at ...: duplicate parameter 'd'
```

The parser only checks the *shape* of each statement. Whether `PREDICT`
appears before `TRAIN` is a question the grammar deliberately left out, so
it's left out here too; that's checked later, by semantic analysis.

## Try it yourself

```
python -m miniml.frontend.parser examples/valid_decision_tree.mml
```

prints the actual tree `parse_program` builds for a real file:

```text
Program
├── DataStmt  path='data/students.csv'
├── FeaturesStmt  names=['attendance', 'reading_hours']
├── TargetStmt  name='performance'
├── SplitStmt
│   └── test_size = BinOp '*'
│       ├── Number 0.1
│       └── Number 2
├── ModelStmt  name='DECISION_TREE'
│   └── max_depth = BinOp '+'
│       ├── Number 2
│       └── Number 1
├── TrainStmt
├── PredictStmt
└── EvaluateStmt
```

`python -m miniml.frontend.parser examples/err_missing_start.mml` prints
the missing-`START` error above instead. The parser has 37 tests covering
every rule and every error message here.

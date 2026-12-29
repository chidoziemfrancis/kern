## One idea, two problems

The last part showed `expr`, `term`, and `factor` building the right tree
for `1 + 2 * 3`, multiplication nested deeper than addition, so it gets
evaluated first. That's one problem arithmetic has to solve:
**precedence**, which operator binds tighter. There's a second,
easier-to-miss problem: **associativity**, what happens when you chain the
*same* operator more than once. `8 - 2 - 1` only has one kind of operator
in it, so precedence has nothing to say, but it still needs one, and only
one, correct answer: `5`, not `7`.

## Precedence, from three rules

A quick reminder of the grammar from two parts ago:

```text
expr   = term , { ( "+" | "-" ) , term } ;
term   = factor , { ( "*" | "/" ) , factor } ;
factor = NUMBER | "(" , expr , ")" ;
```

and the parser methods that implement it, unchanged from last part:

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
```

The trick is which level calls which. `parse_expr` only ever asks
`parse_term` for its operands, never `parse_factor` directly, and
`parse_term` has already finished consuming every `*` and `/` in its path
before it returns. By the time `+` gets a right-hand side, that side is
whatever `parse_term` decided was a complete multiplicative chunk, `2 *
3`, not just `2`. Precedence isn't a rule the parser consults, it's a
consequence of which function is allowed to call which.

## Associativity, from one loop

Here's the test that pins this down:

```python
def test_left_associative():
    e = stmt("SPLIT 8 - 2 - 1").test_size
    assert (e.op, e.left.op, e.right.value) == ("-", "-", 1)
```

The root node's operator is `-`, its *left* child is another `-` node,
and its right child is plain `1`. In other words, the tree is shaped like
`(8 - 2) - 1`, not `8 - (2 - 1)`:

![AST for 8 - 2 - 1: a BinOp '-' node whose left child is another BinOp '-' node holding Number 8 and Number 2, and whose right child is Number 1](/images/associativity-tree.png)

Look again at `parse_expr`'s `while` loop. The first time through, `left`
is `Number 8`. It sees the first `-`, and reassigns
`left = BinOp("-", left, parse_term())`, giving `BinOp(8 - 2)`. The loop
runs again: it sees the *second* `-`, and reassigns `left` again, this
time wrapping the whole previous result: `BinOp(left=BinOp(8-2), 1)`.
Every pass wraps the *previous* answer on the left and bolts the new term
on the right, which is exactly what "left-associative" means. If the
grammar had instead been written to recurse on the right
(`expr = term , [ op , expr ]`), you'd get `8 - (2 - 1)` instead, the
wrong answer for subtraction. The direction of that loop (and the dataflow
in `term` and `factor`) is not a cosmetic detail, it's the entire
difference between right and wrong here.

## Parentheses reset everything

```python
def test_parentheses():
    e = stmt("SPLIT (1 + 2) * 3").test_size
    assert (e.op, e.left.op, e.right.value) == ("*", "+", 3)
```

`factor`, the lowest level, is the one place parentheses are handled:

```python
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

Seeing `(`, `parse_factor` doesn't try to handle what's inside itself, it
calls all the way back up to `parse_expr`, the top of the chain, as if
starting fresh. Whatever comes out, `1 + 2` here, becomes the *result* of
`factor`, with no memory of being wrapped in parentheses at all. That's
why `(1 + 2) * 3` builds a `*` node with a `+` on its left: the
parenthesised addition finishes completely, hands back a single value,
and only then does `term` see a `*` and multiply it by `3`. Nesting a
call back to the top rule from the bottom rule is what lets parentheses
override precedence for an arbitrarily deep expression, with no special
casing anywhere.

## Where this shows up in MiniML

Every one of these rules exists for a reason: `SPLIT 0.1 * 2` and `MODEL
DECISION_TREE (max_depth = 2 + 1)` both need arithmetic, computed once at
compile time rather than copied by hand. The optimizer (a few parts from
now) folds these into plain numbers, `0.2`, `3`, before any Python is
generated, so the tree you've just seen being built is also exactly the
tree the optimizer walks to do that folding.

## Try it yourself

```
python -m pytest tests/test_parser.py -k "precedence or associative or parentheses" -v
```

runs the three tests quoted above directly. Try changing one of them,
swap `8 - 2 - 1` for `8 - (2 - 1)`, for instance, and see which assertion
breaks first; it's a fast way to feel out exactly how much weight these
few lines of parser code are carrying.

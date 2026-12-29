## From a flat list to a shape

The lexer hands the parser a flat list of tokens: `MODEL`, `IDENT`, `(`,
`IDENT`, `=`, `NUMBER`, `)`, and so on, with no structure to them yet.
Before writing a single line of parser code, we need to write down,
precisely, which sequences of tokens are actually legal MiniML. That's
what a grammar is: a set of rules describing the shape a valid program is
allowed to take, so both the parser and anyone reading the grammar agree
on what "legal" means.

## Reading EBNF

MiniML's grammar lives in one file, `docs/grammar.ebnf`, written in a
notation called EBNF (Extended Backus-Naur Form). It needs about four
symbols to read:

| Notation | Means |
|---|---|
| `"TEXT"` | a literal token, exactly this text |
| `{ x }` | zero or more repetitions of `x` |
| `[ x ]` | `x` is optional |
| `a \| b` | either `a` or `b` |

Everything else is just naming: a rule like `data_stmt = "DATA" , STRING ;`
says "a `data_stmt` is the literal token `DATA`, followed by a `STRING`
token." Commas just separate the pieces in sequence; they're punctuation
in the grammar, not punctuation in MiniML itself.

## The whole grammar

Here it is, in full:

```text
program        = { NL } , "START" , NL , { statement , NL } , "END" , { NL } ;

statement      = data_stmt | features_stmt | target_stmt | split_stmt
               | model_stmt | "TRAIN" | "PREDICT" | "EVALUATE" ;

data_stmt      = "DATA" , STRING ;
features_stmt  = "FEATURES" , IDENT , { "," , IDENT } ;
target_stmt    = "TARGET" , IDENT ;
split_stmt     = "SPLIT" , expr ;
model_stmt     = "MODEL" , IDENT , [ "(" , param , { "," , param } , ")" ] ;
param          = IDENT , "=" , expr ;

expr           = term , { ( "+" | "-" ) , term } ;
term           = factor , { ( "*" | "/" ) , factor } ;
factor         = NUMBER | "(" , expr , ")" ;

IDENT          = letter , { letter | digit | "_" } ;
NUMBER         = digit , { digit } , [ "." , digit , { digit } ] ;
STRING         = '"' , { character - ( '"' | newline ) } , '"' ;
NL             = newline , { newline } ;
```

Nineteen rules, and that's the entire language. Let's take it apart.

## The top rule: a program

```text
program = { NL } , "START" , NL , { statement , NL } , "END" , { NL } ;
```

A program is: any number of blank lines, the literal `START`, a newline,
then any number of `statement , NL` pairs, then `END`, then any number of
trailing blank lines. The `{ NL }` at both ends is there so a file that
starts or ends with a blank line (easy to do by accident in any text
editor) isn't rejected for a reason that has nothing to do with the
program's actual content.

## The middle rule: a statement

This is the rule that matters most, because it's the one you reread every
time you add a new kind of line to the language:

```text
statement = data_stmt | features_stmt | target_stmt | split_stmt
          | model_stmt | "TRAIN" | "PREDICT" | "EVALUATE" ;
```

A statement is exactly one of eight shapes, and nothing else is legal
between `START` and `END`. Laid out side by side:

![Railroad diagram of the statement rule: DATA followed by a string, FEATURES followed by a comma-separated identifier list, TARGET followed by an identifier, SPLIT followed by an expression, MODEL followed by an identifier and an optional parenthesized parameter list, or one of the bare keywords TRAIN, PREDICT, EVALUATE](/images/grammar-railroad.png)

Three of these alternatives (`TRAIN`, `PREDICT`, `EVALUATE`) are just a
single keyword, no arguments at all. The rest pair a keyword with
something that has to follow it: `DATA` needs a `STRING`, `TARGET` needs
one `IDENT`, and so on.

## A deliberate gap: order isn't in here

Look closely at the grammar and you'll notice something it *doesn't* say:
nothing stops `EVALUATE` from being the very first statement, before
`DATA`, before `TRAIN`, before anything. Syntactically, a program that
immediately calls `EVALUATE` is perfectly legal.

That's on purpose. The grammar only describes the *shape* of one
statement at a time; whether the *sequence* of statements makes sense
(`DATA` before `FEATURES`, `TRAIN` before `PREDICT`) is left to semantic
analysis, a later stage that actually understands what each statement
does. Baking order into the grammar would mean a much bigger, uglier set
of rules, and worse error messages: a grammar-level failure can only say
"unexpected token," while a semantic check can say exactly what's wrong,
"PREDICT used before TRAIN." We'll see that stage, and those exact
messages, in a later part.

## Another deliberate choice: models aren't keywords

```text
model_stmt = "MODEL" , IDENT , [ "(" , param , { "," , param } , ")" ] ;
```

`DECISION_TREE` and `LOGISTIC_REGRESSION` never appear in the grammar at
all. As far as parsing is concerned, `MODEL` is followed by an ordinary
`IDENT`, the same rule that matches a feature name or a target name. Which
model names are actually *supported* is a question for semantic analysis,
checked against a small table in the backend, not a question for the
grammar. Adding a third model later means adding one line to that table.
It means touching the parser not at all.

## Arithmetic, in three rules

```text
expr = term , { ( "+" | "-" ) , term } ;
term = factor , { ( "*" | "/" ) , factor } ;
factor = NUMBER | "(" , expr , ")" ;
```

`SPLIT 0.1 * 2` and `MODEL DECISION_TREE (max_depth = 2 + 1)` both need
arithmetic, and these three rules are where it comes from. Why three
separate rules instead of one `expr = NUMBER | expr "+" expr | ...`? This
is how a grammar encodes *precedence*: because `term` sits underneath
`expr`, a `*` always binds tighter than a `+`, without needing any extra
machinery to remember "multiplication first." We'll see exactly how a
parser turns this nesting into the right answer for `1 + 2 * 3` in the
next part.

## Try it yourself

Nothing to run yet, a grammar on its own doesn't execute. But it's worth
reading `docs/grammar.ebnf` next to `examples/valid_decision_tree.mml` and
checking, by hand, that every line of the example really does match one
of the eight `statement` shapes above. That's the exact exercise the
parser automates next.

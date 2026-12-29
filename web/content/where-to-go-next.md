## What's actually here

Ten parts ago, MiniML was an idea: replace nine lines of repeated pandas
and scikit-learn boilerplate with eight plain commands. What got built
is a real compiler for that idea, lexer, parser, semantic analyser with a
symbol table, an intermediate representation, an optimizer, and a Python
code generator, every stage written by hand, with 141 tests holding it
all together. Nothing in it is a toy pretending to be a compiler; it's a
genuinely small compiler, which is a different thing.

## What was left out, on purpose

Worth restating from Part 1, because it's the decision that made
everything else possible: MiniML has no loops, no conditionals, no
user-defined functions, no arrays, exactly two models, and reads only
CSV files. None of that is unfinished work. A bigger language would mean
a bigger grammar, more AST node types, more semantic checks, and more
code paths to test, all without teaching anything new about how a
compiler's stages fit together. Small was never the fallback option here,
it was the actual goal.

## If you wanted to extend it, here's roughly what changes

**A third model** is the easy one, and it's easy precisely because of a
design decision from a few parts back: model names were never baked into
the grammar. Adding, say, a random forest means one new entry in
`SUPPORTED_MODELS` (its module and class name) and one new entry in
`MODEL_PARAMS` (its parameters and their valid ranges), in
`miniml/nodes.py` and `miniml/frontend/semantic.py`. The lexer, parser,
and grammar don't change at all.

**Loops or conditionals** are a much bigger step, and it's worth being
honest about why: right now the IR is a flat list, instruction five
always runs after instruction four, unconditionally. A real `IF` or
`WHILE` needs the IR to support jumping, which means new `Op`s like
`JUMP_IF_FALSE` and `LABEL`, a code generator that can emit real Python
`if`/`while` blocks instead of one line per instruction, and a semantic
analyser that can no longer assume a flat, linear sequence of
declarations. It's not an afternoon's work, and that's exactly why it
wasn't in scope here.

**Richer expressions**, comparison operators (`<`, `==`), functions
(`sqrt(x)`), would extend the existing three-level `expr`/`term`/`factor`
grammar with one more level underneath or above it, the same pattern
already used for `+`/`-` versus `*`/`/`. The lexer needs new token
patterns, `_fold` and `evaluate` need new cases, and that's close to the
whole story, this is the part of the compiler explicitly designed to
grow.

**A different target language entirely**, generating R or Julia instead
of Python, is the cleanest illustration of why an IR exists in the first
place. The lexer, parser, semantic analyser, and optimizer wouldn't
change by a single line; the entire change would be a new module next to
`codegen.py` that walks the same `Instr` list and emits different text.
That boundary, everything before the IR doesn't know or care what
language comes out the other end, is the whole architectural payoff of
having one.

**More optimizations** (removing an instruction whose result is never
used, recognising when two instructions compute the same thing twice)
would live in `optimizer.py`, as additional passes alongside constant
folding and the existing dead-instruction removal, following the same
shape: take a list of `Instr`, return a (possibly shorter, possibly
rewritten) list of `Instr`.

**A visual, drag-and-drop editor** for writing MiniML programs wouldn't
touch the compiler at all. It would be a separate front end that
generates MiniML *text*, which then goes through every stage in this
series completely unchanged. That's a useful thing to notice: a
compiler's job ends at "accepts valid source text," and what produces
that text, a human typing, a GUI, another program, is somebody else's
problem entirely.

## The one idea worth keeping

Every stage in this series was a few hundred lines, short enough to read
in one sitting, and each one did exactly one job: characters to tokens,
tokens to a tree, a tree checked for meaning, a tree lowered to flat
instructions, instructions folded and trimmed, instructions turned into
text. A production compiler for a real language is doing the same six
things, at far larger scale, with far more rules at each stage, but it's
the same six things. That's the thing we actually set out to learn by
building this: not how to write a DSL for machine learning specifically,
but that "compiler" isn't one complicated idea, it's several simple ones,
chained together, each one small enough to actually understand.

## Keep going

The whole compiler, every file mentioned across these eleven parts, is on
GitHub, pull requests welcome. If you build your own, or extend this one,
we'd like to hear about it.

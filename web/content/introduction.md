## The itch

Say you want to predict whether a student passes, using their attendance and
how many hours they spend reading. A small, honest machine-learning task.
Here is what writing it in Python actually looks like:

```python
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score

data = pd.read_csv("data/students.csv")
X = data[["attendance", "reading_hours"]]
y = data["performance"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)
model = DecisionTreeClassifier(max_depth=3, random_state=42)
model.fit(X_train, y_train)
predictions = model.predict(X_test)
print(accuracy_score(y_test, predictions))
```

Nothing here is hard, exactly. But none of it is really *about* the
problem, either. It's the same nine lines every time: load, select, split,
build, fit, predict, score. Change the dataset, change the model, and
you're retyping the same shape of program, remembering the same argument
names, in the same order, every time.

## The idea

What if you could write this instead?

```text
START
DATA "data/students.csv"
FEATURES attendance, reading_hours
TARGET performance
MODEL DECISION_TREE
TRAIN
PREDICT
EVALUATE
END
```

That's MiniML: a tiny language with exactly one job, describing this one
shape of task. It isn't a shortcut or a wrapper around the Python above.
It's a real source program, with its own grammar, that a real compiler
reads, checks, and translates into the Python above, stage by stage. We
built that compiler from scratch, in Python, to see how each of those
stages actually works.

## Reading the language

A MiniML program is one command per line, between `START` and `END`:

| Command | Meaning |
|---|---|
| `DATA "file.csv"` | Load the dataset |
| `FEATURES a, b` | Columns used as inputs |
| `TARGET y` | Column to predict |
| `SPLIT 0.2` | Fraction of rows kept for testing (defaults to 0.2 if you leave it out) |
| `MODEL NAME` | Which model to train: `DECISION_TREE` or `LOGISTIC_REGRESSION` |
| `TRAIN` | Train the model on the training rows |
| `PREDICT` | Predict the test rows |
| `EVALUATE` | Report the accuracy |

That's the whole language. Each line names one step of the Python program
above; the compiler's job is to turn that sequence of names into the real
thing, and to catch it if the sequence doesn't make sense: training before
a target is declared, say, or asking for a model that doesn't exist.

## Why so small

MiniML doesn't have loops, conditionals, functions, or more than two
models. That's deliberate, not a limitation we ran out of time to fix. The
point of this project was never to build a language people would actually
reach for. It's to build every stage of a real compiler by hand and
understand what each one does. A bigger language would mean more syntax to
parse and more cases to check, without teaching us anything new about
compilation itself. Small was the feature.

## If you're building your own

If this makes you want to build a compiler of your own, for a class
assignment or just to see how it works, a few things separate "I built a
compiler" from "I called a library and renamed the output":

- **Every stage has to be your own code.** Lexer, parser, semantic checks,
  intermediate representation, optimizer, code generator: none of it
  comes from Lex/Yacc, ANTLR, PLY, Lark, or any other parser-generator.
  Using one answers a different question than the one you're trying to
  learn from.
- **It has to actually cover the classic stages**, not just some of them:
  lexical analysis, syntax analysis, semantic analysis, an intermediate
  representation, at least one real optimization, and target code
  generation. Skipping a stage doesn't make it "mini," it makes it
  incomplete.
- **It has to run end to end.** A parser that accepts valid programs and
  rejects invalid ones is only half a compiler. The output has to be a
  program that actually executes and does the thing.
- **Pick your scope before you start, and keep it small on purpose.** We
  committed to one file format (CSV), two models, and no control flow,
  before writing a line of code. A big promised scope you half-deliver
  teaches less than a tiny one you finish.
- **Test the failures, not just the successes.** Half the interesting work
  in a compiler is in its error messages. Feed it something broken on
  purpose and make sure it fails clearly, at the right line, for the right
  reason.

## The plan

Here's where the rest of this goes:

- **Turning Text into Tokens**: the lexer, regular expressions, keywords,
  and why order matters.
- **Writing Down the Grammar**: the EBNF grammar MiniML programs have to
  follow.
- **Building the Syntax Tree**: a hand-written recursive-descent parser.
- **Arithmetic and Precedence**: how `0.1 * 2` gets parsed correctly.
- **The Symbol Table and Semantic Checks**: catching mistakes the grammar
  can't.
- **Intermediate Code**: a small, uniform instruction set between the
  front end and the back end.
- **A Small Optimizer**: constant folding and removing redundant
  instructions.
- **Generating and Running Python**: turning instructions into the
  program at the top of this page.
- **Testing the Compiler**: valid programs, broken programs, and what
  should happen to each.
- **Where to Go Next**: what we'd add if we kept going.

## Try it

The whole thing is on GitHub, pull requests welcome. Clone it, drop in your
own CSV, and see what the compiler makes of it.

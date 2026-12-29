## Two different questions, two different kinds of test

"Does the compiler work?" is really two separate questions. One: does
every individual piece, the lexer, the parser, the semantic checks, the
optimizer, do exactly what it claims, on its own? Two: does the whole
pipeline, run the way an actual user would run it, from a terminal,
produce the right compiled program or the right error message? MiniML's
test suite answers both, with 141 tests total, most of them small and
focused on one stage, and a handful that deliberately drive the real
command-line entry point end to end.

## The six cases a MiniML program can hit

The project brief specifies six situations a compiler like this has to
handle correctly, and each one has its own real test:

```python
@pytest.mark.parametrize("name", ["valid_decision_tree", "valid_logistic"])
def test_1_valid_program_passes_frontend(cli, name):
    code, out, err = cli(example(name), "--stage", "symbols")
    assert (code, err) == (0, "")
    assert "DECISION_TREE" in out or "LOGISTIC_REGRESSION" in out


def test_2_missing_start_is_syntax_error(cli):
    code, _, err = cli(example("err_missing_start"))
    assert code == 1
    assert err.splitlines() == [
        "Syntax error at line 2, column 1: expected START at the beginning "
        "of the program, found 'DATA'",
        '   2 | DATA "data/students.csv"',
        "     | ^",
    ]


def test_3_undeclared_target_is_semantic_error(cli):
    code, _, err = cli(example("err_undeclared_target"))
    assert code == 1
    assert err.startswith("Semantic error at line 6, column 1: TRAIN needs TARGET declared first")


def test_4_unsupported_model_is_semantic_error(cli):
    code, _, err = cli(example("err_unsupported_model"))
    assert code == 1
    assert "unsupported model 'NEURAL_NET'" in err
```

and, split across two tests because the brief's sixth case actually has
two separate correct behaviours depending on *when* you ask:

```python
def test_6_missing_csv_passes_frontend_with_warning(cli):
    code, out, _ = cli(example("err_missing_csv"), "--stage", "symbols")
    assert code == 0
    assert "not found; column checks skipped" in out

@needs_backend
def test_6_missing_csv_is_runtime_error(cli, tmp_path):
    code, _, err = cli(example("err_missing_csv"), "-o", tmp_path / "p.py", "--run")
    assert code == 1
    assert "Runtime error" in err
```

Recognise that from a few parts back: the warning at compile time, and
the real failure only once the generated program actually runs, is
exactly the behaviour semantic analysis and the runner were each
designed to produce. These tests are what prove it.

## Exactly where that caret comes from

Notice `test_2` isn't just checking the error's text, it's checking the
exact three lines printed, including a line pointing a caret (`^`)
straight at column 1. That formatting lives in the CLI driver
(`miniml/cli.py`), not in the error classes themselves:

```python
def format_error(error: CompilerError, source: str) -> str:
    text = str(error)
    lines = source.splitlines()
    if 1 <= error.line <= len(lines):
        code = lines[error.line - 1]
        gutter = f"{error.line:>4} | "
        pad = "".join(c if c == "\t" else " " for c in code[: error.col - 1])
        text += f"\n{gutter}{code}\n{' ' * (len(gutter) - 2)}| {pad}^"
    return text
```

Every error carries a `line` and `col` (back from the very first part,
the lexer stamping every token with its position), and `format_error`
uses them to pull the *actual offending source line* out of the file and
print it underneath the message, with a caret built character by
character up to `error.col`. The `pad` line even preserves real tab
characters rather than collapsing them to spaces, so the caret still
lines up under a line indented with tabs, not just spaces.

## A fixture that drives the real thing

```python
@pytest.fixture
def cli(monkeypatch, capsys):
    monkeypatch.chdir(ROOT)

    def run(*args):
        code = main([str(a) for a in args])
        out, err = capsys.readouterr()
        return code, out, err

    return run
```

Every test above calls `main()`, the exact function `python -m miniml`
calls, not some internal shortcut. `capsys` captures whatever it prints
to stdout and stderr, and the test asserts against *that*, the literal
text a person would see in their terminal. That's deliberate: it means
these tests can't pass by accident while the actual command-line tool is
broken in some way the test never exercised.

## Testing two halves of a project, independently

```python
needs_backend = pytest.mark.skipif(not backend_ready(), reason="backend not written yet")
```

Worth pausing on this one line, because of what it made possible: MiniML
was built by two people, Dozie on the frontend (lexer through semantic
analysis) and Moses on the backend (IR through code generation), on
separate branches, at the same time. Frontend-only tests, tokens, parsing,
semantic errors, don't need the backend to exist at all and always run.
Backend-dependent tests, actually running a compiled program, are marked
`@needs_backend` and simply skip, rather than fail, until
`miniml.backend.runner` and friends are real modules. That let both halves
of the project be tested, and merged, independently, without one half's
incomplete work breaking the other half's CI.

## 141 tests, by stage

| File | Tests | Covers |
|---|---:|---|
| `test_lexer.py` | 22 | tokens, keywords, every lexical error |
| `test_parser.py` | 37 | every grammar rule, precedence, every syntax error |
| `test_semantic.py` | 43 | the symbol table and all five semantic checks |
| `test_ir_optimizer.py` | 9 | IR generation, folding, dedup |
| `test_codegen.py` | 7 | generated Python for each instruction |
| `test_end_to_end.py` | 16 | the CLI, the six required cases, driver behaviour |
| `test_nodes.py` | 7 | the shared AST/IR data structures |

## Try it yourself

```
python -m pytest -q
```

reports all 141, passing. Run just one file, `python -m pytest
tests/test_end_to_end.py -v`, to see the six required cases (and the
driver's other behaviour) by name, or drop `-k missing_start` onto any run
to isolate a single test while you're changing the code it covers.

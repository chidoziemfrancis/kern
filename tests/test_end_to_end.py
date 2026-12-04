from pathlib import Path

import pytest

from miniml.cli import backend_ready, main

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"

needs_backend = pytest.mark.skipif(not backend_ready(), reason="backend not written yet")


@pytest.fixture
def cli(monkeypatch, capsys):
    monkeypatch.chdir(ROOT)

    def run(*args):
        code = main([str(a) for a in args])
        out, err = capsys.readouterr()
        return code, out, err

    return run


def example(name):
    return EXAMPLES / f"{name}.mml"


# ---- section 4.10 test table: frontend rows ----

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


def test_6_missing_csv_passes_frontend_with_warning(cli):
    code, out, _ = cli(example("err_missing_csv"), "--stage", "symbols")
    assert code == 0
    assert "not found; column checks skipped" in out


# ---- section 4.10 test table: rows that need the backend ----

@needs_backend
@pytest.mark.parametrize("name", ["valid_decision_tree", "valid_logistic"])
def test_1_valid_program_compiles(cli, tmp_path, name):
    out_file = tmp_path / f"{name}.py"
    code, _, _ = cli(example(name), "-o", out_file)
    assert code == 0 and out_file.exists()
    compile(out_file.read_text(), str(out_file), "exec")


@needs_backend
def test_5_valid_program_runs(cli, tmp_path):
    code, out, _ = cli(example("valid_decision_tree"), "-o", tmp_path / "p.py", "--run")
    assert code == 0
    assert "accuracy" in out.lower()


@needs_backend
def test_split_before_data_runs(cli, tmp_path):
    src = tmp_path / "split_first.mml"
    src.write_text(
        'START\nSPLIT 0.25\nDATA "data/students.csv"\nFEATURES attendance, reading_hours\n'
        "TARGET performance\nMODEL DECISION_TREE\nTRAIN\nPREDICT\nEVALUATE\nEND\n"
    )
    code, out, _ = cli(src, "-o", tmp_path / "p.py", "--run")
    assert code == 0
    assert "Training rows: 45, test rows: 15" in out


@needs_backend
def test_6_missing_csv_is_runtime_error(cli, tmp_path):
    code, _, err = cli(example("err_missing_csv"), "-o", tmp_path / "p.py", "--run")
    assert code == 1
    assert "Runtime error" in err


# ---- driver behaviour ----

def test_stage_tokens(cli):
    code, out, _ = cli(example("valid_logistic"), "--stage", "tokens")
    assert code == 0
    assert out.splitlines()[0].split() == ["POS", "TYPE", "LEXEME"]


def test_stage_ast(cli):
    code, out, _ = cli(example("valid_logistic"), "--stage", "ast")
    assert code == 0
    assert out.splitlines()[0] == "Program"


def test_lexical_error_shows_caret(cli, tmp_path):
    src = tmp_path / "bad.mml"
    src.write_text("START\n  SPLIT 0.2 % 3\nEND\n")
    code, _, err = cli(src, "--stage", "tokens")
    assert code == 1
    assert err.splitlines() == [
        "Lexical error at line 2, column 13: unexpected character '%'",
        "   2 |   SPLIT 0.2 % 3",
        "     |             ^",
    ]


def test_missing_source_file(cli):
    code, _, err = cli("nope.mml")
    assert code == 1
    assert err.startswith("error: cannot read nope.mml")


def test_stage_cannot_combine_with_run(cli):
    with pytest.raises(SystemExit) as exit_:
        cli(example("valid_logistic"), "--stage", "ast", "--run")
    assert exit_.value.code == 2


@pytest.mark.skipif(backend_ready(), reason="backend is written")
def test_backend_not_ready_message(cli):
    code, _, err = cli(example("valid_decision_tree"))
    assert code == 3
    assert err.startswith("Backend not ready: miniml.backend.ir_gen.generate_ir()")

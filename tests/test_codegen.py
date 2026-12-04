from pathlib import Path

import pytest

from miniml.backend.codegen import generate_python
from miniml.backend.runner import run_program, write_program
from miniml.errors import MiniMLRuntimeError
from miniml.nodes import Instr, Op


def _pipeline(csv: str, model: str = "DECISION_TREE", params: dict | None = None):
    return [
        Instr(Op.LOAD_CSV, (csv,)),
        Instr(Op.SELECT_FEATURES, (("a", "b"),)),
        Instr(Op.SELECT_TARGET, ("y",)),
        Instr(Op.SPLIT, (0.5,)),
        Instr(Op.INIT_MODEL, (model, params or {})),
        Instr(Op.FIT),
        Instr(Op.PREDICT),
        Instr(Op.EVALUATE),
    ]


def test_generate_python_has_expected_statements():
    code = generate_python(_pipeline("data/students.csv", params={"max_depth": 3}))

    assert "import pandas as pd" in code
    assert "from sklearn.tree import DecisionTreeClassifier" in code
    assert "pd.read_csv('data/students.csv')" in code
    assert "X = data[['a', 'b']]" in code
    assert "y = data['y']" in code
    assert "train_test_split(X, y, test_size=0.5, random_state=42)" in code
    assert "model = DecisionTreeClassifier(max_depth=3, random_state=42)" in code
    assert 'print(f"Accuracy: {accuracy:.2%}")' in code
    compile(code, "<generated>", "exec")


def test_generate_python_logistic_imports():
    code = generate_python(_pipeline("data.csv", model="LOGISTIC_REGRESSION"))

    assert "from sklearn.linear_model import LogisticRegression" in code
    assert "model = LogisticRegression(random_state=42)" in code


def test_generated_program_reports_each_step(tmp_path, capsys):
    csv = tmp_path / "d.csv"
    csv.write_text("a,b,y\n" + "".join(f"{i},{i * 2},{'pass' if i % 2 else 'fail'}\n" for i in range(20)))
    out = tmp_path / "gen.py"
    write_program(generate_python(_pipeline(str(csv))), out)

    assert run_program(out) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == f"Loaded 20 rows and 3 columns from {csv}"
    assert lines[1:4] == ["Features: a, b", "Target: y", "Training rows: 10, test rows: 10"]
    assert lines[4].startswith("Model trained: DecisionTreeClassifier(random_state=42)")
    assert lines[5].startswith("Sample predictions: [")
    assert lines[6].startswith("Accuracy: ") and lines[6].endswith("%")


def test_path_with_braces_is_safe():
    compile(generate_python(_pipeline("data/{weird}.csv")), "<generated>", "exec")


def test_write_program_creates_parent_directories(tmp_path):
    path = tmp_path / "nested" / "deep" / "out.py"

    assert write_program("x = 1\n", path) == path
    assert path.read_text() == "x = 1\n"


def test_run_program_runs_code_and_relays_output(tmp_path, capsys):
    csv = tmp_path / "d.csv"
    csv.write_text(
        "a,b,y\n"
        "1,2,pass\n3,4,fail\n5,6,pass\n7,8,fail\n9,10,pass\n11,12,fail\n"
    )
    out = tmp_path / "gen.py"
    write_program(generate_python(_pipeline(str(csv))), out)

    assert run_program(out) == 0
    assert "accuracy" in capsys.readouterr().out.lower()


def test_run_program_raises_runtime_error_on_failure(tmp_path):
    out = tmp_path / "bad.py"
    write_program("raise ValueError('boom')\n", out)

    with pytest.raises(MiniMLRuntimeError):
        run_program(out)

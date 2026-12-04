from pathlib import Path

import pytest

from miniml.errors import SemanticError
from miniml.frontend.ast_printer import expr_text
from miniml.frontend.lexer import tokenize
from miniml.frontend.parser import parse
from miniml.frontend.semantic import analyze

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"

CSV = """a,b,name,y,score,same
1,2,x,pass,0.5,k
3,4,z,fail,1.5,k
5,6,w,pass,2.5,k
"""

DATA = 'DATA "d.csv"'
FULL = [DATA, "FEATURES a, b", "TARGET y", "MODEL DECISION_TREE", "TRAIN", "PREDICT", "EVALUATE"]


@pytest.fixture
def check(tmp_path):
    (tmp_path / "d.csv").write_text(CSV)

    def run(*lines):
        src = "START\n" + "\n".join(lines) + "\nEND\n"
        return analyze(parse(tokenize(src)), base_dir=tmp_path)

    return run


def semantic_error(check, *lines):
    with pytest.raises(SemanticError) as err:
        check(*lines)
    return err.value


# ---- valid programs and the symbol table ----

def test_valid_program_fills_symbol_table(check):
    table = check(DATA, "FEATURES a, b", "TARGET y", "SPLIT 0.1 * 3",
                  "MODEL DECISION_TREE (max_depth = 2 + 1)", "TRAIN", "PREDICT", "EVALUATE")
    assert table.dataset == "d.csv"
    assert table.columns == ["a", "b", "name", "y", "score", "same"]
    assert table.features == ["a", "b"]
    assert table.target == "y"
    assert table.model == "DECISION_TREE"
    assert expr_text(table.test_size) == "0.1 * 3"
    assert expr_text(table.params["max_depth"]) == "2 + 1"
    assert table.trained and table.predicted
    assert table.warnings == []


def test_symbol_attributes(check):
    table = check(*FULL)
    assert table.lookup("feature:a").type == "numeric"
    target = table.lookup("target")
    assert (target.type, target.value, target.line) == ("text", "classes: fail, pass", 4)
    assert table.lookup("model").value == "sklearn.tree.DecisionTreeClassifier"
    assert table.lookup("dataset").value == "6 columns, 3 rows"


def test_target_before_features_is_fine(check):
    assert check(DATA, "TARGET y", "FEATURES a", "MODEL DECISION_TREE", "TRAIN").features == ["a"]


def test_numeric_whole_number_target_is_fine(check):
    assert check(DATA, "FEATURES b", "TARGET a").target == "a"


def test_dump(check):
    lines = check(*FULL).dump().splitlines()
    assert lines[0].split() == ["NAME", "KIND", "TYPE", "VALUE", "LINE"]
    assert lines[2].split()[:3] == ["d.csv", "dataset", "csv"]
    assert any(line.split()[:2] == ["DECISION_TREE", "model"] for line in lines)


# ---- warnings (repeats are left for the optimizer to remove) ----

def test_repeated_actions_warn(check):
    table = check(*FULL[:5], "TRAIN", "PREDICT", "PREDICT", "EVALUATE", "EVALUATE")
    assert table.warnings == [
        "line 7: repeated TRAIN has no effect",
        "line 9: repeated PREDICT has no effect",
        "line 11: repeated EVALUATE has no effect",
    ]


def test_no_train_warns(check):
    assert check(DATA).warnings == ["line 1: program never trains a model (no TRAIN)"]


def test_missing_dataset_defers_to_runtime(check):
    table = check('DATA "nope.csv"', "FEATURES anything", "TARGET whatever",
                  "MODEL DECISION_TREE", "TRAIN")
    assert table.columns is None
    assert table.lookup("feature:anything").type == "unknown"
    assert "not found; column checks skipped" in table.warnings[0]


# ---- semantic errors ----

@pytest.mark.parametrize("lines,line,message", [
    # dataset declared
    (["FEATURES a"], 2, "FEATURES used before DATA"),
    (["TARGET y"], 2, "TARGET used before DATA"),
    ([DATA, DATA], 3, "DATA declared twice (first on line 2)"),
    # target specified
    ([DATA, "FEATURES a", "MODEL DECISION_TREE", "TRAIN"], 5, "TRAIN needs TARGET declared first"),
    ([DATA, "TARGET y", "TARGET y"], 4, "TARGET declared twice"),
    ([DATA, "TARGET grade"], 3, "column 'grade' not found in 'd.csv'"),
    ([DATA, "TARGET same"], 3, "fewer than two classes"),
    ([DATA, "TARGET score"], 3, "continuous values"),
    # features valid
    ([DATA, "FEATURES a, shoe_size"], 3, "column 'shoe_size' not found"),
    ([DATA, "FEATURES a, a"], 3, "feature 'a' listed twice"),
    ([DATA, "FEATURES name"], 3, "feature 'name' is not numeric"),
    ([DATA, "FEATURES a", "FEATURES b"], 4, "FEATURES declared twice"),
    ([DATA, "TARGET y", "FEATURES a, y"], 4, "'y' is the target and cannot also be a feature"),
    ([DATA, "FEATURES a, b", "TARGET b"], 4, "'b' is a feature and cannot also be the target"),
    # model supported
    ([DATA, "MODEL NEURAL_NET"], 3, "unsupported model 'NEURAL_NET'"),
    ([DATA, "MODEL DECISION_TREE (depth = 3)"], 3, "unknown parameter 'depth' for DECISION_TREE"),
    ([DATA, "MODEL DECISION_TREE (max_depth = 2.5)"], 3, "'max_depth' must be a whole number"),
    ([DATA, "MODEL DECISION_TREE (max_depth = 1 - 1)"], 3, "'max_depth' must be >= 1, got 0"),
    ([DATA, "MODEL LOGISTIC_REGRESSION (C = 0)"], 3, "'C' must be > 0"),
    ([DATA, "MODEL DECISION_TREE", "MODEL DECISION_TREE"], 4, "MODEL declared twice"),
    # valid sequence
    ([DATA, "TRAIN"], 3, "TRAIN needs FEATURES, TARGET, MODEL declared first"),
    (FULL[:4] + ["PREDICT"], 6, "PREDICT used before TRAIN"),
    (FULL[:5] + ["EVALUATE"], 7, "EVALUATE used before PREDICT"),
    (FULL[:5] + ["SPLIT 0.2"], 7, "SPLIT must come before TRAIN"),
    # values
    (["SPLIT 1.5"], 2, "SPLIT must be between 0 and 1, got 1.5"),
    (["SPLIT 0"], 2, "SPLIT must be between 0 and 1"),
    (["SPLIT 0.2", "SPLIT 0.3"], 3, "SPLIT declared twice"),
])
def test_semantic_errors(check, lines, line, message):
    err = semantic_error(check, *lines)
    assert err.line == line
    assert message in err.message


def test_division_by_zero_points_at_operator(check):
    err = semantic_error(check, "SPLIT 1 / (2 - 2)")
    assert (err.line, err.col, err.message) == (2, 9, "division by zero")


def test_unreadable_dataset(check, tmp_path):
    (tmp_path / "folder.csv").mkdir()
    assert "cannot read dataset" in semantic_error(check, 'DATA "folder.csv"').message


def test_empty_dataset(check, tmp_path):
    (tmp_path / "empty.csv").write_text("")
    assert "is empty" in semantic_error(check, 'DATA "empty.csv"').message


# ---- the example programs ----

def analyze_example(name):
    return analyze(parse(tokenize((EXAMPLES / name).read_text())), base_dir=ROOT)


@pytest.mark.parametrize("name", ["valid_decision_tree.mml", "valid_logistic.mml"])
def test_valid_examples(name):
    table = analyze_example(name)
    assert table.trained and table.predicted and table.warnings == []


@pytest.mark.parametrize("name,message", [
    ("err_undeclared_target.mml", "TRAIN needs TARGET declared first"),
    ("err_unsupported_model.mml", "unsupported model 'NEURAL_NET'"),
])
def test_error_examples(name, message):
    with pytest.raises(SemanticError, match=message):
        analyze_example(name)


def test_missing_csv_example_compiles():
    assert analyze_example("err_missing_csv.mml").columns is None

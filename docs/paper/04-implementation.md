# CHAPTER FOUR: SYSTEM IMPLEMENTATION AND TESTING

<!-- Target: 6 pages. Screenshots: regenerate with `python scripts/screenshots.py`. -->

## 4.1 Development Environment

: Table 4.1: Development environment

| Component | Technology |
|---|---|
| Implementation language | Python 3 |
| IDE | Visual Studio Code |
| Lexical analyser | Python regular expressions (`re`) |
| Syntax analyser | Hand-written recursive-descent parser |
| Intermediate representation | Python data structures (dataclasses) |
| ML library | Scikit-learn |
| Data processing | Pandas |
| Numerical processing | NumPy |
| Testing | pytest |

## 4.2 Implementation of the Lexical Analyser

> **Write:** how the lexer identifies keywords, identifiers, strings,
> operators, separators and numbers. Source:
> `docs/changes/2026-12-04-lexer.md`.

![Figure 4.1: Sample MiniML source program](../screenshots/2026-12-04-source-program.png){width=80%}

![Figure 4.2: Token output of the lexical analyser](../screenshots/2026-12-04-lexer-tokens.png){width=70%}

![Figure 4.3: Lexical error for an invalid character](../screenshots/2026-12-04-lexer-error.png){width=80%}

## 4.3 Implementation of the Syntax Analyser

> **Write:** how the recursive-descent parser checks the grammar, and how
> precedence works. Source: `docs/changes/2026-12-04-parser.md`.

![Figure 4.4: Abstract syntax tree](../screenshots/2026-12-04-parser-ast.png){width=80%}

## 4.4 Implementation of Semantic Analysis

> **Write:** how the compiler checks that (i) the dataset is declared,
> (ii) the target is specified, (iii) the features are valid, (iv) the
> model is supported, and (v) commands come in a valid order. Source:
> `docs/changes/2026-12-04-semantic.md`.

![Figure 4.5: Semantic error for an undeclared target](../screenshots/2026-12-04-semantic-undeclared-target.png){width=80%}

![Figure 4.6: Semantic error for an unsupported model](../screenshots/2026-12-04-semantic-unsupported-model.png){width=90%}

## 4.5 Symbol Table Implementation

> **Write:** how symbols and their attributes are stored and looked up.

![Figure 4.7: Symbol table](../screenshots/2026-12-04-symbol-table.png){width=90%}

## 4.6 Intermediate Code Generation

> **Moses — write:** how the AST becomes IR instructions, including the
> default 20% split and why a SPLIT written before DATA is moved after it.
> Source: `docs/changes/2026-12-04-backend.md`.

![Figure 4.8: Intermediate code](../screenshots/backend-ir.png){width=80%}

## 4.7 Code Optimization

> **Moses — write:** constant folding and removal of redundant
> instructions, and why they are appropriate. Compare Figure 4.8 with
> Figure 4.9: `0.1 * 2` becomes `0.2` and `2 + 1` becomes `3`.

![Figure 4.9: Intermediate code after optimization](../screenshots/backend-optimized-ir.png){width=80%}

## 4.8 Python Code Generation

> **Moses — write:** how each IR instruction becomes Python statements.
> Listing 4.1 is the complete program generated from
> `examples/valid_decision_tree.mml` (Figure 4.1).

**Listing 4.1:** Generated Python program (`sample-generated.py`)

```{.python include="sample-generated.py"}
```

## 4.9 System Execution

> **Moses — write:** walk through Figure 4.10 line by line: dataset
> loading, feature selection, training, prediction and accuracy evaluation.

![Figure 4.10: Execution of the generated program](../screenshots/backend-run.png){width=90%}

## 4.10 System Testing and Results

: Table 4.2: Test cases

| Test | Input condition | Expected result | Observed result |
|:---:|---|---|---|
| 1 | Valid MiniML program | Successful compilation | Compiled to output/valid_decision_tree.py |
| 2 | Missing START keyword | Syntax error | Syntax error at line 2, column 1 |
| 3 | Undeclared target variable | Semantic error | Semantic error at line 6: TRAIN needs TARGET |
| 4 | Unsupported model | Semantic error | Semantic error at line 6: unsupported model |
| 5 | Valid dataset and features | Successful execution | Ran; accuracy 91.67% |
| 6 | Missing CSV file | Runtime error | Runtime error: FileNotFoundError |

![Figure 4.11: Test 2, syntax error for a missing START keyword](../screenshots/2026-12-04-parser-error.png){width=90%}

![Figure 4.12: Test 6, runtime error for a missing CSV file](../screenshots/backend-runtime-error.png){width=95%}

![Figure 4.13: Automated test results](../screenshots/tests.png){width=90%}

> **Write:** explain the observed results. Tests 3 and 4 are shown in
> Figures 4.5 and 4.6, and test 5 in Figure 4.10. Figure 4.13 shows the
> automated suite: 141 tests, all passing.

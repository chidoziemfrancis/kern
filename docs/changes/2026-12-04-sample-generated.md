# Sample generated Python file

**Author:** Dozie  **Area:** docs
**Branch / PR:** docs/sample-generated / #<number>

## What changed
Added `docs/paper/sample-generated.py`, the Python program the compiler
generates from `examples/valid_decision_tree.mml`, and included its full text
in section 4.8 of the paper as **Listing 4.1**. It replaces the screenshot of
the same code, so later figures moved up by one (Figure 4.11 is now 4.10, and
so on).

## Why
Section 4.8 of the brief says "Include a sample generated .py file". Files in
`output/` are not committed, so until now the generated code existed only as
a screenshot.

## How it works
- `build.sh` compiles `examples/valid_decision_tree.mml` into
  `docs/paper/sample-generated.py` before building the paper, so the sample
  always matches the current compiler.
- `include-code.lua` is a small pandoc filter. A code block written as
  ```` ```{.python include="sample-generated.py"} ```` is replaced with the
  contents of that file, so the code is never pasted by hand.

## How to see it / test it
```
docs/paper/build.sh
python docs/paper/sample-generated.py
```
Expected: the paper builds with Listing 4.1 in section 4.8, and the sample
runs on its own, ending with `Accuracy: 91.67%`.

## Evidence
[sample-generated.py](../paper/sample-generated.py)

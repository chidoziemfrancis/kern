# CHAPTER TWO: LITERATURE REVIEW

<!-- Target: 3 pages. The brief requires reviewing 3 textbooks; see 06-references.md for suggestions. Cite in APA 7 style, e.g. (Aho et al., 2006). -->

## 2.1 Introduction to Compiler Construction

> **Write:** the purpose and importance of compiler construction.

## 2.2 Overview of Compiler Architecture

> **Write:** the phases of a compiler (lexical, syntax and semantic
> analysis, intermediate code generation, optimization, code generation),
> how they pass data to each other, and the role of the symbol table and
> error handler. Front end versus back end.

## 2.3 Traditional and Modern Compilers

> **Write:** traditional compilers that produce machine code compared with
> modern approaches: virtual machines and bytecode, just-in-time
> compilation, and source-to-source compilation (transpilers). MiniML is a
> source-to-source compiler.

## 2.4 Domain-Specific Programming Languages

> **Write:** what a DSL is, internal versus external DSLs, and examples
> (SQL, HTML, regular expressions, Makefiles, LaTeX).

## 2.5 Python as a Target Language

> **Write:** Python's role in software development and machine learning,
> and why it makes a practical target (readable, huge ML ecosystem, runs
> anywhere).

## 2.6 Review of Related Systems and Technologies

> **Write one short paragraph each:**

- **Python compiler architecture** (CPython: source → tokens → AST →
  bytecode):
- **Scikit-learn:**
- **Pandas:**
- **NumPy:**
- **Existing parsing tools** (Lex/Yacc, ANTLR, PLY, Lark), and why we wrote
  our own parser instead:

## 2.7 Identified Research Gap

> **Write:** the gap MiniML fills: a beginner still has to learn Python and
> library APIs to train even a simple model, and existing tools are either
> full programming languages or graphical tools with no visible compilation
> process. MiniML offers a tiny declarative language whose compilation is
> fully visible, stage by stage.

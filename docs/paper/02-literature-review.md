# CHAPTER TWO: LITERATURE REVIEW

## 2.1 Introduction to Compiler Construction

Compiler construction is one of the foundational areas of computer science.
It is concerned with the theory and engineering of programs that translate
from one language to another. Its importance goes far beyond the compiler
itself: the techniques developed for compilers — scanning, parsing, type
checking, intermediate representations and code generation — recur
throughout computing, in interpreters, database query engines, syntax
highlighters and tools that read configuration files. Studying compilers
therefore teaches how languages are defined precisely and how a large
program can be built as a sequence of small, well-understood
transformations (Aho et al., 2006; Cooper & Torczon, 2022).

### 2.1.1 Review of Three Textbooks

**Aho et al. (2006), *Compilers: Principles, Techniques, and Tools*.**
This textbook explains how regular expressions define tokens, grammars
specify valid syntax, and semantic analysis checks properties that the
grammar alone cannot enforce. MiniML uses these distinctions: a missing
`START` is a syntax error, whereas training without a `TARGET` is a
semantic error even though `TRAIN` is itself a valid statement. MiniML
retains the separation of phases without needing a parser generator.

**Cooper and Torczon (2022), *Engineering a Compiler*.** The book treats
intermediate representation as an engineering choice: its form should suit
the analyses and transformations the compiler needs. MiniML's operations
are sequential, so a flat list of instructions is sufficient. The
optimiser can fold settings such as `2 + 1` before the backend emits Python,
without the control-flow representations needed for branching programs.

**Nystrom (2021), *Crafting Interpreters*.** The book demonstrates how to
build a scanner and a recursive-descent parser by hand and how to express
operator precedence in a grammar. MiniML applies that approach to model
settings and test-split expressions, where multiplication binds more
strongly than addition. Unlike the interpreter in the book, MiniML lowers
the tree to an intermediate form and produces Python source for execution.

## 2.2 Overview of Compiler Architecture

A conventional compiler is organised as a pipeline of phases. The front end
is concerned with understanding the source program: the lexical analyser
(scanner) reads characters and groups them into tokens; the syntax analyser
(parser) checks the tokens against the grammar and builds an abstract syntax
tree; and the semantic analyser checks the meaning of the tree, using a
symbol table that records every declared name and its attributes. The back
end is concerned with producing the target program: the intermediate code
generator lowers the checked tree into a language-independent form, an
optimiser improves that form, and the code generator finally emits target
code. An error handler runs alongside every phase so that a mistake is
reported with its location as early as possible (Aho et al., 2006).

## 2.3 Traditional and Modern Compilers

Traditional compilers translate directly into the machine code of a
particular processor, producing fast native programs but tying the result to
one platform. Modern compilers take several alternative approaches. Many
target a virtual machine and bytecode, as Java and Python do, trading some
speed for portability. Others compile at run time, using just-in-time
compilation to convert frequently executed code paths into native
instructions on the fly. A third group translates between two high-level
languages; these are called source-to-source compilers or transpilers.
MiniML belongs to this last group: it reads a MiniML program and emits
Python, leaving the Python interpreter to handle the final execution.

## 2.4 Domain-Specific Programming Languages

A domain-specific language (DSL) is a language designed for a narrow problem
area rather than for general-purpose programming (Fowler, 2010). DSLs come
in two forms. An internal DSL is embedded in a host language and reuses its
syntax, such as a fluent API in Python or Java; an external DSL has its own
grammar and its own compiler or interpreter. Familiar external DSLs include
SQL for database queries, HTML for documents, regular expressions for
pattern matching, Makefiles for builds and LaTeX for typesetting. In every
case the DSL wins by letting the user say only what matters in the domain,
leaving the general machinery to the host tool. MiniML is an external DSL
for a small corner of machine learning.

## 2.5 Python as a Target Language

Python is one of the most widely used programming languages in the world and
is the dominant language of data science and machine learning. Its ecosystem
provides high-quality libraries for almost every step of a machine-learning
workflow: NumPy for numerical arrays (Harris et al., 2020), pandas for
tabular data (McKinney, 2010), and scikit-learn for model training and
evaluation (Pedregosa et al., 2011). Python is also readable and runs on
many platforms. These qualities make it an ideal target for a
source-to-source compiler: generated Python is easy for a student to
inspect, and it can call the same libraries a hand-written program would
use.

## 2.6 Review of Related Systems and Technologies

**Python compiler architecture.** The reference implementation, CPython,
follows the classic architecture: source text is tokenised, parsed into an
AST, compiled to bytecode, and then executed by a virtual machine. MiniML
mirrors this structure at a higher level, except that its target is readable
Python source rather than bytecode.

**Scikit-learn.** Scikit-learn is the standard Python library for classical
machine learning (Pedregosa et al., 2011). It provides the
`DecisionTreeClassifier`, `LogisticRegression`, `train_test_split` and
`accuracy_score` facilities that the generated MiniML programs use. MiniML
does not reimplement learning algorithms; it generates calls to this
library.

**Pandas.** Pandas is a library for loading and manipulating tabular data
(McKinney, 2010). The generated programs use `pandas.read_csv` to load the
dataset and column indexing to select features and the target.

**NumPy.** NumPy provides the efficient numerical arrays on which pandas and
scikit-learn are built (Harris et al., 2020). It is used indirectly by the
generated program through those libraries.

**Existing parsing tools.** Mature tools such as Lex and Yacc, ANTLR, PLY
and Lark generate scanners and parsers from grammar specifications. They are
powerful, but using one would have defeated the purpose of the assignment,
which requires the students to implement the compiler components themselves.
MiniML's lexer is built with Python regular expressions and its parser is a
hand-written recursive-descent parser, so every stage of the compilation is
the team's own work.

## 2.7 Identified Research Gap

The technologies described above are powerful, but they leave a gap for a
beginner. To train even a simple model, a student must first learn Python,
then learn the APIs of pandas and scikit-learn, and then write the same
boilerplate for every new dataset. For this course, the gap is not a lack of machine-learning tools; it is the
need for a small example that both hides repetitive Python setup from the DSL
user and exposes each translation stage to the compiler student. MiniML
addresses that teaching need for tabular classification by making the tokens,
AST, symbol table, intermediate code and generated Python inspectable.

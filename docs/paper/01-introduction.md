# CHAPTER ONE: INTRODUCTION

<!-- Target: 3 pages -->

## 1.1 Background to the Study

A programming language is a formal notation that lets a person describe
computation precisely enough for a machine to carry out, yet readably enough
for other people to understand. High-level languages such as Python, Java
and C allow programmers to think in terms of variables, loops, functions and
objects rather than in the raw bit patterns a processor actually executes.
A computer, however, understands only its own machine language, so every
high-level program must eventually be translated into a form the machine can
run.

A compiler is the program that performs this translation. It takes a source
program written in one language and converts it into an equivalent target
program in another language (Aho et al., 2006). This is not a single step
but a pipeline of well-defined stages: the source is read character by
character and grouped into tokens by the lexical analyser; the tokens are
organised into a tree by the syntax analyser; the tree is checked for
meaning by the semantic analyser with the help of a symbol table; an
intermediate representation is then generated, optimised, and finally
lowered to target code (Cooper & Torczon, 2022). Each stage solves one part
of the translation problem and passes a cleaner, more structured form of the
program to the next.

Modern compiler technology extends this classic architecture in several
directions. Some compilers target virtual machines and bytecode rather than
physical processors; some compile lazily at run time using just-in-time
compilation; and others translate from one high-level language to another.
This last kind, called a source-to-source compiler or transpiler, is
especially attractive for building small languages quickly: instead of
emitting machine code, the compiler emits a well-understood host language
and lets that language's own toolchain finish the job. Python is an
excellent choice of host. It is readable, widely taught, runs on almost
every platform, and has a mature ecosystem for data handling and machine
learning built on pandas, NumPy and scikit-learn. A domain-specific compiler
that emits Python therefore inherits all of that infrastructure, while still
giving its author complete control over every compilation stage.

## 1.2 Statement of the Problem

Writing a machine-learning program in Python, even a simple one, requires
the programmer to repeat the same set of instructions every time: import the
libraries, load the dataset from a CSV file, select the feature columns and
the target column, split the data into training and testing sets, create and
configure a model, train it, make predictions, and measure accuracy. For a
beginner these steps are long, easy to get wrong, and full of distracting
details such as remembering function names and argument order. The same
block of boilerplate must be typed again for every new dataset or model.

A small domain-specific language can remove most of this burden. If the user
can describe the task in a few plain commands — which file to load, which
columns are the inputs, which column to predict, and which model to use —
then a compiler can expand those commands into the full, correct Python
program automatically. This is the problem MiniML sets out to solve: to
design a tiny, readable language for machine-learning tasks and to build the
compiler that translates it into executable Python, stage by stage.

## 1.3 Aim and Objectives

**Aim:** to design and implement a mini domain-specific compiler that
translates simple machine-learning instructions into executable Python code.

**Objectives:**

i. to design a simple domain-specific language for expressing
   machine-learning instructions;
ii. to develop a lexical analyser for identifying language tokens;
iii. to implement a syntax analyser for validating program structures;
iv. to develop a semantic analyser for checking variable declarations and
    instructions;
v. to construct an intermediate representation of the source program;
vi. to implement basic code optimization techniques;
vii. to generate executable Python code from the intermediate
     representation; and
viii. to test the compiler using sample machine-learning programs.

## 1.4 Significance of the Study

The main value of this project is educational. Building the MiniML compiler
required the team to implement, by hand, every classical stage of a
compiler — scanning, parsing, semantic checking, intermediate code,
optimisation and code generation — rather than calling an existing parser
library. This turns the theory taught in the course into working code and
makes concepts such as tokenisation, precedence, symbol tables and
intermediate representations concrete.

The project is also relevant to programming-language development and to
machine-learning automation. It shows how a small, carefully scoped language
can make a common computing task far simpler to express, which is the same
idea behind real domain-specific languages in industry. Finally, because the
compiler emits readable Python, the project demonstrates that
source-to-source compilation is a practical way to build new languages on
top of a mature host ecosystem.

## 1.5 Scope of the Study

The compiler is limited to:

i. CSV dataset loading;
ii. feature selection;
iii. target variable declaration;
iv. two models: Decision Tree and Logistic Regression;
v. model training;
vi. prediction;
vii. accuracy evaluation; and
viii. Python source-code generation.

## 1.6 Definition of Key Terms

- **Compiler:** a program that translates a source program written in one
  language into an equivalent program in another language, reporting errors
  found during the translation (Aho et al., 2006).
- **Domain-Specific Language (DSL):** a small programming language designed
  for one particular problem area, such as database queries or machine
  learning, rather than for general-purpose programming (Fowler, 2010).
- **Lexical Analysis:** the first stage of compilation, in which the source
  text is grouped into meaningful tokens such as keywords, identifiers,
  numbers and operators.
- **Syntax Analysis:** the stage in which tokens are checked against the
  language's grammar and organised into a tree that represents the
  program's structure.
- **Semantic Analysis:** the stage that checks whether a syntactically valid
  program actually makes sense, for example that every name used has been
  declared and has the right type.
- **Abstract Syntax Tree (AST):** a tree representation of a program that
  keeps the essential structure of the source while discarding surface
  details such as punctuation.
- **Intermediate Representation (IR):** a machine- and language-independent
  form of a program used between the front and back ends of a compiler to
  make optimisation and code generation easier.
- **Code Optimization:** the process of transforming a program into a
  functionally equivalent but more efficient form, such as folding constant
  expressions or removing redundant instructions.
- **Code Generation:** the final stage of compilation, in which the
  intermediate representation is translated into the target language or
  machine code.

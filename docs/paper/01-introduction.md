# CHAPTER ONE: INTRODUCTION

<!-- Target: 3 pages -->

## 1.1 Background to the Study

> **Write:** what programming languages and compilers are; how a compiler
> translates a source program into a form a computer can execute; modern
> compiler technology (multi-stage pipelines, source-to-source compilation);
> and why Python suits a domain-specific compiler as its *target* language.

## 1.2 Statement of the Problem

> **Write:** writing a machine-learning program in Python means repeating
> the same instructions every time: load the CSV, select features and the
> target, split the data, create and train the model, predict, and measure
> accuracy. This is tedious and error-prone for beginners. Explain how a
> small domain-specific language could reduce it to a few plain commands.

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

> **Write:** the educational value (every classic compiler stage built by
> hand), its relevance to compiler construction and language design, and
> its use for automating machine-learning workflows.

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

> **Write one or two sentences for each:**

- **Compiler:**
- **Domain-Specific Language (DSL):**
- **Lexical Analysis:**
- **Syntax Analysis:**
- **Semantic Analysis:**
- **Abstract Syntax Tree (AST):**
- **Intermediate Representation (IR):**
- **Code Optimization:**
- **Code Generation:**

::: {custom-style="Title Page"}
![](babcock-logo.jpg){width=1.2in}

BABCOCK UNIVERSITY, ILISHAN-REMO

SCHOOL OF COMPUTING

DEPARTMENT OF COMPUTER SCIENCE

&nbsp;

**Course title:** Compiler Construction

**Course code:** BU-CSC 403

&nbsp;

DESIGN AND IMPLEMENTATION OF A MINI DOMAIN-SPECIFIC COMPILER FOR MACHINE LEARNING USING PYTHON CODE GENERATION

&nbsp;

**Group members**
:::

| S/N | Name | Matric No. |
|:---:|---|---|
| 1 | Offor Chidoziem Francis | 23/2077 |
| 2 | Ogunyemi Oyetola Moses | 23/2537 |
| 3 | Ogundeji Abiola Emmanuel | 23/2411 |
| 4 | Ogunleye Olamilekan Samuel | 23/0332 |
| 5 | Ogidinta Marvelous Ezinwa | 23/1056 |
| 6 | Oguntunde-Kayode Praise | 23/2335 |


::: {custom-style="Title Page"}
&nbsp;

**Lecturer:** Dr. Adekola F.F.

**Date of submission:** [date]
:::

::: {custom-style="Front Heading"}
ABSTRACT
:::

This term paper presents the design and implementation of MiniML, a mini
domain-specific compiler that translates a small declarative machine-learning
language into executable Python code. The problem addressed is that writing
even a simple machine-learning program in Python requires the programmer to
repeat the same steps every time: loading a CSV dataset, selecting features
and a target, splitting the data, training a model, making predictions and
measuring accuracy. MiniML reduces these steps to a few plain commands such
as `DATA`, `FEATURES`, `TARGET`, `MODEL`, `TRAIN`, `PREDICT` and `EVALUATE`.
The compiler was implemented from scratch in Python 3 and performs every
classical stage of compilation: lexical analysis, syntax analysis, semantic
analysis with a symbol table, intermediate code generation, code
optimisation, and target code generation that produces a runnable Python
program built on pandas and scikit-learn. Constant folding and the removal
of redundant instructions were implemented as simple optimisations. The
compiler was tested with valid and invalid programs covering the
assignment's six test cases; it compiles valid programs successfully, reports
precise errors for invalid ones, and generates Python programs whose
decision-tree and logistic-regression models achieve 91.67% and 100%
accuracy respectively. The result is a working compiler that demonstrates
each stage of compiler construction.

**Keywords:** compiler construction, domain-specific language, lexical
analysis, recursive-descent parsing, code generation, machine learning

::: {custom-style="Front Heading"}
TABLE OF CONTENTS
:::

```{=openxml}
<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \o "1-3" \h \z \u </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>Right-click here and choose Update Field to build the table of contents.</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>
```

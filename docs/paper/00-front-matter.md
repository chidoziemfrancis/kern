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

| S/N     | Name                                               | Matric No.        |
|:-------:|----------------------------------------------------|-------------------|
| 1 | Offor Chidoziem Francis | 23/2077 |
| 2 | Ogunyemi Oyetola Moses | 23/2537 |
| 3 | Ogundeji Abiola Emmanuel | 23/2411 |
| 4 | Ogunleye Olamilekan Samuel | 23/0332 |
| 5 | Ogidinta Marvelous Ezinwa | 23/1056 |
| 6 | Oguntunde-Kayode Praise | 23/2335 |


::: {custom-style="Title Page"}
&nbsp;

**Lecturer:** Dr. Adekola F.F.

**Date of submission:** Mid-semester
:::

::: {custom-style="Front Heading"}
ABSTRACT
:::

::: {custom-style="Paper Abstract"}
Writing a small machine-learning classifier in Python involves repeating
steps for loading data, selecting columns, training a model and measuring
accuracy. This project designed and implemented MiniML, a domain-specific
language that expresses those operations as short commands and translates
them into executable Python. The compiler was written in Python 3 with a
hand-written lexical analyser and recursive-descent parser. It checks
semantics using a symbol table, lowers the abstract syntax tree to an
intermediate representation, then folds constant expressions and removes
redundant instructions. The code generator converts the optimised
instructions into Python calls to pandas and scikit-learn. Six test cases
verified successful compilation and execution, as well as the reporting of
syntax, semantic and runtime errors. On the 12-row test portion of the sample
CSV dataset, the generated decision tree correctly classified 11 rows and
the logistic regression model correctly classified all 12. The completed
compiler demonstrates the stages of source-to-source compilation through
outputs that students can inspect independently.

**Keywords:** compiler construction, domain-specific language, machine learning
:::

::: {custom-style="Contents Heading"}
TABLE OF CONTENTS
:::

::: {#paper-contents}
:::

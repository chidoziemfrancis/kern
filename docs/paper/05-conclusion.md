# CHAPTER FIVE: CONCLUSION AND RECOMMENDATIONS

<!-- Target: 2 pages -->

## 5.1 Summary

This project designed and implemented MiniML, a mini domain-specific
compiler that translates a small declarative language for machine learning
into executable Python code. The work proceeded through the classical stages
of compiler construction. First, the MiniML language and its grammar were
designed, together with the abstract syntax tree and intermediate
representation shared between the front and back ends. Then a regex-based
lexical analyser, a recursive-descent parser, a semantic analyser and a
symbol table were implemented, followed by intermediate code generation,
constant folding and redundant-instruction removal, Python code generation,
and a runner that executes the generated program. The compiler was tested
against the six test cases specified in the assignment, and the automated
test suite of 141 tests passes in full. The generated programs, built on
pandas and scikit-learn, train a decision tree and a logistic regression
model that achieve 91.67% and 100% accuracy respectively on the sample
dataset.

## 5.2 Conclusion

The project achieved its aim. Each of the eight objectives in section 1.3
was met: a domain-specific language was designed, and a lexical analyser, a
syntax analyser, a semantic analyser, an intermediate representation, an
optimiser and a Python code generator were all implemented and tested by the
team, without importing any existing parser. Building each stage by hand
made the theory of compiler construction concrete. The lexer demonstrated
how a program is reduced to tokens; the parser showed how a grammar drives a
recursive-descent implementation and how precedence is encoded in the
grammar; the semantic analyser and symbol table showed how meaning is
checked and recorded; and the IR, optimiser and code generator showed how a
front end can be separated from a back end and how a small, readable
language can be expanded into a complete target program. The result is a
working source-to-source compiler whose every stage is visible and
testable.

## 5.3 Recommendations

The following improvements are recommended for future work:

i. supporting additional machine-learning algorithms, such as random
   forest, support vector machines and linear regression;
ii. introducing conditional statements and loops so that more complex
    programs can be expressed;
iii. supporting more complex mathematical expressions, including functions
     and logical operators;
iv. adding a graphical programming interface so that non-programmers can
    describe tasks visually;
v. generating other target languages, such as R or Julia, from the same
   intermediate representation; and
vi. introducing more advanced optimisation techniques, such as dead-code
    elimination and common-subexpression elimination.

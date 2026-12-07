import os
import pypandoc

os.chdir(os.path.dirname(os.path.abspath(__file__)))

files = [
    "00-front-matter.md",
    "01-introduction.md",
    "02-literature-review.md",
    "03-analysis-design.md",
    "04-implementation.md",
    "05-conclusion.md",
    "06-references.md",
]

pypandoc.convert_file(
    files,
    to="docx",
    format="markdown",
    outputfile="term-paper.docx",
    extra_args=[
        "--lua-filter=include-code.lua",
        "--from=markdown",
        "--reference-doc=reference.docx",
        "--resource-path=.",
    ],
)
print("wrote term-paper.docx")

#!/usr/bin/env sh
set -e
cd "$(dirname "$0")"
(cd ../.. && python3 -m miniml examples/valid_decision_tree.mml -o docs/paper/sample-generated.py >/dev/null)
pandoc 0*.md \
  --lua-filter include-code.lua \
  --lua-filter contents.lua \
  --from markdown \
  --reference-doc reference.docx \
  --resource-path . \
  -o term-paper.docx
echo "wrote docs/paper/term-paper.docx"

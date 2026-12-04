#!/usr/bin/env sh
set -e
cd "$(dirname "$0")"
pandoc 0*.md \
  --from markdown \
  --reference-doc reference.docx \
  --resource-path . \
  -o term-paper.docx
echo "wrote docs/paper/term-paper.docx"

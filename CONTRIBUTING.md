# Contributing

How we work on the MiniML compiler. Please read this before your first change.

## 1. Work on your own part

| Area | Folder | Owner |
|---|---|---|
| Frontend: lexer, parser, symbol table, semantic analysis | `miniml/frontend/` | Dozie |
| Backend: intermediate code, optimizer, code generation, runner | `miniml/backend/` | Moses |
| Shared: AST and intermediate-code definitions, errors, CLI | `miniml/nodes.py`, `miniml/errors.py`, `miniml/cli.py` | Both |

- Change only your own folder. If you need a change in the other person's
  part, ask them.
- **Shared files need both people to agree before they change.** The backend
  depends on what the frontend produces, so a change to `nodes.py` can break
  the other person's work.

## 2. Branch, then open a pull request to `main`

Never push directly to `main`. For each piece of work:

1. Update your copy of main:
   ```
   git checkout main
   git pull
   ```
2. Create a branch named after the area and the task:
   ```
   git checkout -b frontend/lexer
   ```
   Other examples: `backend/optimizer`, `docs/grammar`.
3. Make your changes and **write the change note** (see section 3).
4. Push the branch and open a pull request against `main`:
   ```
   git push -u origin frontend/lexer
   ```
5. The other owner looks it over. Merge once they approve.

Keep each pull request to one task: one stage, one fix, or one document.

## 3. Document every change in `docs/`

**Every pull request must add a change note in `docs/changes/`.** The term
paper is written from these notes, especially Chapter 4. A pull request
without a note isn't finished.

**Filename:** `YYYY-MM-DD-short-title.md`, for example
`2026-12-05-lexer.md`.

**Copy this template:**

```markdown
# <Title>

**Author:** <name>  **Area:** frontend | backend | shared | docs
**Branch / PR:** <branch name> / #<number>

## What changed
One or two sentences.

## Why
The reason, or which section of the assignment this covers (e.g. section 4.2).

## How it works
A short explanation, enough for someone to write it up in the report.

## How to see it / test it
The command to run and what output to expect.

## Evidence
Links to the screenshots in docs/screenshots/, named <date>-<topic>.png,
e.g. docs/screenshots/2026-12-05-lexer-tokens.png
```

**Screenshots are generated, not taken by hand.** Add an entry for your
command to the `SHOTS` list in `scripts/screenshots.py`, then run:

```
python scripts/screenshots.py            # regenerate all screenshots
python scripts/screenshots.py optimizer  # only those whose name contains "optimizer"
```

The script runs each command for real and saves its output as a
terminal-style image. Rerun it whenever the output changes, so the
screenshots always match the code. The backend entries are already in the
list; they are skipped until the backend is written.

**Where other documents go:**

| What | Where |
|---|---|
| Change notes, one per pull request | `docs/changes/` |
| Language grammar (EBNF) | `docs/grammar.ebnf` |
| Architecture diagram, flowchart | `docs/diagrams/` |
| Screenshots of output and test results | `docs/screenshots/` |

Name files in lowercase with hyphens and a date prefix, so they sort in order.

## 4. Before you open the pull request

- [ ] Your change stays inside your own area, or the other owner has agreed to it
- [ ] The tests pass: `pytest`
- [ ] You added a change note in `docs/changes/`
- [ ] Screenshots are regenerated with `python scripts/screenshots.py`
- [ ] No generated files, datasets you didn't mean to add, or `.venv/` are included

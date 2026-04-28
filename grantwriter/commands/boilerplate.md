---
description: Manage the boilerplate library — extract canonical paragraphs from a corpus, retrieve them under a word limit, update canonical text, or scan for staleness.
argument-hint: <extract|retrieve|update>
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:boilerplate

Manage the boilerplate library of reusable canonical paragraphs. Four operations: `extract` pulls candidates from a corpus; `retrieve` returns the best-fit paragraph under a word limit; `update` writes a revised canonical paragraph back to the library; `scan` flags stale paragraphs whose OKB source data has changed.

## Steps

1. Invoke `boilerplate-management` — dispatch on the first argument:
   - **`extract <corpus-path>`** — invoke `boilerplate_extractor.py --corpus <corpus-path>`; write scored candidates for human review.
   - **`retrieve --topic <topic> --word-limit <n>`** — invoke `boilerplate_retriever.py`; return highest-scoring paragraph(s) within `<n>` words.
   - **`update --id <paragraph-id> --source <file>`** — invoke `boilerplate_diff.py`; PAUSE to confirm diff before overwriting canonical record.
   - **`scan`** — invoke `staleness_scanner.py`; flag paragraphs whose OKB entities updated since last review.
2. Log all `update` and `extract` writes with timestamp and operator identity to `boilerplate-library/`.

## Output

- `boilerplate-library/<paragraph-id>.md` — canonical paragraph file (created or updated).
- `boilerplate-staleness-report.md` (scan only) — paragraphs flagged for review with last-updated dates.

## Notes

- `retrieve` never modifies the library; it is a read-only lookup.
- Staleness flags are advisory, not blocking; a human must decide whether to update or retire the paragraph.
- See `skills/boilerplate-management/SKILL.md` for paragraph schema, scoring criteria, and library layout.

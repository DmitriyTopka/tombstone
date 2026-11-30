---
inclusion: fileMatch
fileMatchPattern: "tests/**"
---

# Testing rules

- `pytest` only, as a dev dependency.
- Session fixtures live in `tests/fixtures/`, with home paths removed.
- Use `tmp_path` for anything that writes.
- Node tests are skipped when node is missing.

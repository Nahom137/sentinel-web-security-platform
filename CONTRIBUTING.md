# Contributing

- Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).
- Every feature ships with tests; `pytest` and `ruff check` must pass.
- No scan module may run without passing the scope/authorization gate.
- Never add features that bypass authorization, evade detection, or exploit beyond proof-of-concept detection.

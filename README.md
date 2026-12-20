# SENTINEL
Web attack surface discovery and vulnerability intelligence platform (work in progress).

**Status:** Milestone 1 — architecture and project foundation. Scanning is disabled by design until scope enforcement lands (Milestone 3).

## Run
```bash
docker compose up --build        # API at http://localhost:8000/docs
docker compose --profile lab up  # adds OWASP Juice Shop on 127.0.0.1:3000
```
## Test
```bash
cd backend && pip install -e ".[dev]" && pytest -q
```
See `docs/ARCHITECTURE.md` for design and the milestone plan.

> Use only on systems you own or are explicitly authorized to test.

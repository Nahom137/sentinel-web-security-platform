# SENTINEL
Web attack surface discovery and vulnerability intelligence platform (work in progress).

**Status:** Milestone 2 — database schema, migrations, authentication, role-based access and audit log. Scanning is disabled by design until scope enforcement lands (Milestone 3).

## Run
```bash
docker compose up --build        # API at http://localhost:8000/docs
docker compose --profile lab up  # adds OWASP Juice Shop on 127.0.0.1:3000
```
## First admin
```bash
cd backend
export SENTINEL_DATABASE_URL=postgresql+psycopg2://sentinel:sentinel@localhost:5432/sentinel
alembic upgrade head
python -m app.cli create-admin --email you@example.com   # prompts for password
```
Docker: `docker compose exec api python -m app.cli create-admin --email you@example.com`

## Test
```bash
cd backend && pip install -e ".[dev]" && pytest -q
# also run migration tests against PostgreSQL:
SENTINEL_TEST_POSTGRES_URL=postgresql+psycopg2://user:pass@localhost:5432/testdb pytest -q
```
The Postgres test **drops and recreates the `public` schema** of the database you point it at. Use a throwaway database.
See `docs/ARCHITECTURE.md` for design and the milestone plan.

> Use only on systems you own or are explicitly authorized to test.

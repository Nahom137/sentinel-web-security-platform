# SENTINEL

**An Advanced Web Attack Surface Discovery and Vulnerability Intelligence Platform**

SENTINEL is an ongoing cybersecurity engineering project designed to discover web attack surfaces, identify security weaknesses, and organize vulnerability intelligence through evidence-based analysis.

## Project Status

**Current milestone: 1 — Backend Foundation Completed**

- [x] Initial project architecture
- [x] FastAPI backend foundation
- [x] Database integration foundation
- [x] Automated backend tests
- [x] Security-conscious configuration
- [ ] Authentication and role-based access control
- [ ] Target authorization and scope enforcement
- [ ] Web attack surface discovery
- [ ] Vulnerability assessment engine
- [ ] React dashboard and reporting

Scanning is intentionally disabled until target authorization and scope enforcement are implemented.

## Technology Stack

- **Backend:** Python, FastAPI
- **Database:** PostgreSQL, SQLAlchemy
- **Frontend:** React, Vite (planned)
- **Testing:** Pytest, Ruff
- **Deployment:** Docker, Docker Compose

## Getting Started

### Run with Docker

```bash
docker compose up --build
```

API documentation: http://localhost:8000/docs

Optional OWASP Juice Shop testing environment:

```bash
docker compose --profile lab up --build
```

### Run Backend Tests

```bash
cd backend
pip install -e ".[dev]"
pytest -v
```

## Project Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Security Policy](SECURITY.md)
- [Contribution Guidelines](CONTRIBUTING.md)

## Security and Ethical Use

SENTINEL is developed for authorized security testing, cybersecurity education, and research.

Only assess systems you own or have explicit permission to test. Unauthorized scanning and testing are not permitted.

## Development

This project is under active development. Features will be implemented, tested, and documented incrementally. Planned capabilities should not be considered implemented until verified.



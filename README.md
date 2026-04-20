# Hiking Tracker

A personal project built to learn backend engineering from scratch — starting with a Python CLI and progressively scaling to a production-grade API with a database, containerisation, cloud deployment, AI features, and CI/CD.

Each stage is developed on its own branch and merged into `main` with the branch preserved, so the full learning history is visible.

---

## Branch History

| Branch                | Stage | What was added                                              |
| --------------------- | ----- | ----------------------------------------------------------- |
| `main`                | —     | This README only                                            |
| `stage/01-cli`        | 1     | Python CLI, CSV storage, OOP, pytest                        |
| `stage/02-fastapi`    | 2     | FastAPI REST endpoints, Pydantic models                     |
| `stage/03-postgresql` | 3     | PostgreSQL database, SQLAlchemy ORM, Alembic migrations     |
| `stage/04-docker`     | 4     | Dockerfile, docker-compose (FastAPI + PostgreSQL)           |
| `stage/05-aws`        | 5     | Deployed to AWS EC2, S3 exports, AWS Bedrock AI suggestions |
| `stage/06-kubernetes` | 6     | Kubernetes YAML, Minikube, AWS EKS deployment               |
| `stage/07-cicd`       | 7     | GitHub Actions — test → build → push → deploy               |

> Branches are preserved after merging. Checkout any branch to see the project at that exact stage.

---

## Previous Stages

### Stage 1: Python CLI

A command-line application to log, update, delete and analyse hikes. Built using core Python only — no frameworks, no database.

### Features

- Add a hike with name, date, difficulty
- List all hikes with formatted dates
- Update an existing hike
- Delete a hike
- Yearly stats — count and difficulty breakdown per year
- Full summary across all hikes

### Tech

- Python 3.12
- CSV file storage
- OOP — `Hike` class with `@property` decorators, type hints, docstrings
- pytest — 20+ tests with `tmp_path` and `monkeypatch` for CSV isolation

### Project Structure

```
project.py          ← Hike class + all functions + main menu
test_project.py     ← pytest test suite
requirements.txt    ← pytest
hikes.csv           ← auto-created on first run
```

### Run

```bash
pip install -r requirements.txt
python project.py
```

### Test

```bash
pytest test_project.py -v
```

### What the Hike class covers

```python
class Hike:
    def __init__(self, name: str, date: str, difficulty: str): ...
    def to_dict(self) -> dict: ...

    @property
    def year(self) -> int: ...         # extracts year from YYYYMMDD

    @property
    def formatted_date(self) -> str: ...  # returns YYYY-MM-DD
```

Validation on all three fields — empty name, invalid date format, invalid difficulty — all raise `ValueError`.

---

## Current Stage

### Stage 2 — FastAPI

Convert CLI functions into REST API endpoints.

```
GET    /hikes              list all hikes
POST   /hikes              add a hike
PUT    /hikes/{name}       update a hike
DELETE /hikes/{name}       delete a hike
GET    /hikes/stats/{year} yearly stats
```

Pydantic models for request/response validation. Auto-generated docs at `/docs`.

## Upcoming Stages

### Stage 3 — PostgreSQL

Replace CSV with a real PostgreSQL database. Raw SQL with psycopg2 first, then SQLAlchemy ORM, then Alembic for migrations.

### Stage 4 — Docker

`Dockerfile` for the FastAPI app. `docker-compose.yml` running FastAPI + PostgreSQL together. Single command startup.

```bash
docker-compose up
```

### Stage 5 — AWS + Bedrock

- Deploy to AWS EC2
- S3 for CSV exports
- AI hike suggestions via AWS Bedrock

```
POST /hikes/suggest
→ reads past hikes from DB
→ calls Claude on AWS Bedrock
→ returns personalised suggestion based on difficulty history
```

### Stage 6 — Kubernetes

Kubernetes YAML files. Deploy to Minikube locally, then AWS EKS. Deployments with 2 replicas, Services, ConfigMaps for environment variables.

### Stage 7 — CI/CD

GitHub Actions pipeline on every push to main:

```
push → pytest → docker build → push to Docker Hub → deploy to K8s
```

---

## Git Workflow

Every stage lives on its own branch. Branches are never deleted after merging so the full history is browsable.

# branch stays visible on GitHub forever

```



## Author

Ashwin S Bharadwaj
[LinkedIn](https://linkedin.com/in/ashwin-s-bharadwaj) · [GitHub](https://github.com/CheesyStew)
```

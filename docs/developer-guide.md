# Developer guide

## Local quality setup

Backend tooling requires Python 3.12. Frontend tooling requires Node.js 22.

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cd ../frontend
npm install
cd ..
backend/.venv/bin/pre-commit install
```

## Run checks

```bash
make quality
```

Individual commands:

```bash
make backend-quality
make frontend-quality
```

## Commit style

Use Conventional Commits, for example:

```text
feat(upload): add PDF validation service
test(api): cover rejected non-PDF uploads
docs(adr): document storage strategy
```

## Branches

Create focused branches from an up-to-date `main`. Pull requests must pass CI before merge.

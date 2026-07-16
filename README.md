# PaperChart

PaperChart is an open-source platform for turning scientific results into traceable, reproducible charts.

## Current status

Sprint 0 foundation: FastAPI backend, Next.js frontend, PostgreSQL, Redis, Docker Compose, and CI.

## Run on Ubuntu 24.04

```bash
sudo apt update
sudo apt install -y git docker.io docker-compose-v2
sudo usermod -aG docker "$USER"
newgrp docker

git clone https://github.com/JGEL/paperchart-paperchart.git
cd paperchart-paperchart
docker compose up --build
```

Open:

- Frontend: http://localhost:3000
- API: http://localhost:8000
- API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/api/v1/health

## Principles

1. Every extracted value must remain traceable to its source.
2. AI-assisted values must be reviewable before use.
3. Transformations and figures must be reproducible.
4. Core workflows should not depend on a single AI provider.

## Roadmap

- Sprint 1: PDF upload, hashing, metadata, and storage.
- Sprint 2: text, table, image, and caption extraction.
- Sprint 3: common scientific-results data model.
- Sprint 4: provider-neutral AI extraction.
- Sprint 5: visual validation editor.
- Sprint 6: publication-ready chart and export engine.

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.


## Paper upload API

After starting the stack, apply migrations with `make migrate`. Upload a PDF with `POST /api/v1/papers` using a multipart field named `file`. Files are validated, hashed with SHA-256, stored in the persistent `paper_storage` volume, and recorded in PostgreSQL. Re-uploading identical content returns the existing record.

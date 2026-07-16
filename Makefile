.PHONY: up down logs migrate test lint format typecheck quality backend-quality frontend-quality precommit

up:
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f

migrate:
	docker compose exec backend alembic upgrade head

test:
	cd backend && python -m pytest

lint:
	cd backend && ruff check .
	cd frontend && npm run lint

format:
	cd backend && ruff format .
	cd frontend && npm run format

typecheck:
	cd backend && python -m mypy app
	cd frontend && npm run typecheck

backend-quality:
	cd backend && ruff format --check .
	cd backend && ruff check .
	cd backend && python -m mypy app
	cd backend && python -m pytest

frontend-quality:
	cd frontend && npm run format:check
	cd frontend && npm run lint
	cd frontend && npm run typecheck
	cd frontend && npm run build

quality: backend-quality frontend-quality

precommit:
	pre-commit run --all-files

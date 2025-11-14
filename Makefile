.PHONY: help
help:
	@echo "Available targets:"
	@echo "  make docker-up   - Start docker services"
	@echo "  make docker-down - Stop docker services"
	@echo "  make test        - Run all tests with coverage"
	@echo "  make db-migrate  - Run database migrations"
	@echo "  make db-seed     - Seed database with filings"
	@echo "  make db-reset    - Reset database and reseed"
	@echo "  make run         - Start development server"

.PHONY: test
test:
	uv run pytest tests/ -v --cov=src --cov-report=term-missing

.PHONY: db-migrate
db-migrate:
	uv run alembic upgrade head

.PHONY: db-seed
db-seed:
	uv run python scripts/seed_database.py

.PHONY: db-reset
db-reset:
	uv run alembic downgrade base
	uv run alembic upgrade head
	uv run python scripts/seed_database.py

.PHONY: run
run:
	uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

.PHONY: docker-up
docker-up:
	docker compose up -d

.PHONY: docker-down
docker-down:
	docker compose down

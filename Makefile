.PHONY: install run lint format test docker-up docker-down

install:
	uv sync --all-groups

run:
	uv run python -m app.main

format:
	uv run ruff format app/ tests/

lint:
	uv run pylint app/

test:
	uv run pytest tests/

docker-up:
	docker compose up --build

docker-down:
	docker compose down

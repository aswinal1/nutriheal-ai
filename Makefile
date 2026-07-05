.PHONY: install playground run test lint clean

install:
	uv sync

playground:
	uv run agents-cli playground --port 8080

run:
	uv run python -m app.agent

test:
	uv run pytest tests/unit tests/integration

lint:
	uv run ruff check app/
	uv run ty check


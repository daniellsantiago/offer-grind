.PHONY: fix check migrate

fix:
	uv run ruff format .
	uv run ruff check --fix .

check:
	uv run ruff check .
	uv run pyright

migrate:
	uv run alembic upgrade head

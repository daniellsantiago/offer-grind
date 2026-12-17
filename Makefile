.PHONY: fix check

fix:
	uv run ruff format .
	uv run ruff check --fix .

check:
	uv run ruff check .
	uv run pyright

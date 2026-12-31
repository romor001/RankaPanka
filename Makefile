.PHONY: check lint test

check: lint test

lint:
	env -u PYTHONPATH uv run ruff check .

test:
	env -u PYTHONPATH uv run pytest -q

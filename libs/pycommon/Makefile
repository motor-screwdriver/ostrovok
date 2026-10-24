.PHONY: lint test-unit test-int test-contract test-mut
lint:
	uv run ruff check src tests
	uv run ruff format --check src tests
	uv run mypy src
	python3 ../../scripts/check_size.py src tests

test-unit:
	uv run pytest -q tests -m "not integration and not contract"

test-int:
	uv run pytest -q tests -m integration

test-contract:
	uv run pytest -q tests -m contract

test-mut:
	@echo "pycommon: mutation testing не требуется (не domain backend/agents)"

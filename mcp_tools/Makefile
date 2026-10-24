# mcp_tools: 8 MCP-серверов (python -m odin_mcp, порт 8100)
UV := uv run

.PHONY: lint test test-unit test-int test-contract test-mut run

lint:
	$(UV) ruff check src tests
	$(UV) ruff format --check src tests
	$(UV) mypy src
	$(UV) lint-imports
	python3 ../scripts/check_size.py src tests

test: test-unit test-int test-contract

test-unit:
	$(UV) pytest -q tests/unit

test-int:
	$(UV) pytest -q tests/integration

test-contract:
	$(UV) pytest -q tests/contract

test-mut:
	@echo "mutation testing — только domain backend/agents; для mcp_tools no-op"

run:
	$(UV) python -m odin_mcp

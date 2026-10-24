# agents: воркер агентов (python -m odin_agents, health/metrics :9101)
UV := uv run

.PHONY: lint test test-unit test-int test-contract test-mut run seed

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

test-mut: ## mutmut только по odin_agents/domain, цель >= 70%
	rm -rf mutants
	$(UV) mutmut run
	$(UV) python tests/mutation_score.py

run:
	$(UV) python -m odin_agents

seed:
	$(UV) python -m odin_agents seed

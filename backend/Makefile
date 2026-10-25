# backend: FastAPI + Alembic (python -m odin_api, python -m odin_api.migrate)
UV := uv run

.PHONY: lint test test-unit test-int test-contract test-mut run migrate eval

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

test-mut: ## mutmut по odin_api/domain, цель >= 70%
	rm -rf mutants
	$(UV) mutmut run
	$(UV) python tests/mutation_score.py

eval: ## точность Query Understanding на catalog/golden/qu.yaml
	$(UV) pytest -q -m eval tests/unit/test_qu_eval.py

run:
	$(UV) python -m odin_api

migrate:
	$(UV) python -m odin_api.migrate

.PHONY: eval-poc demo-poc
eval-poc: ## Offline synthetic PoC metrics, no main DB or Gemini
	$(UV) python ../scripts/evaluate_poc.py

demo-poc: ## Three offline synthetic demonstrations
	$(UV) python ../scripts/demo_poc.py

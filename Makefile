.PHONY: lint typecheck security complexity test coverage quality precommit

PYTHON := $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo python3; fi)
SRC := core adapters

lint:
	$(PYTHON) -m ruff check $(SRC)

typecheck:
	$(PYTHON) -m mypy $(SRC)

security:
	$(PYTHON) -m bandit -r $(SRC) -ll

complexity:
	$(PYTHON) -m radon cc $(SRC) -nb --total-average | tee radon.txt; \
	AVG=$$(grep -m1 "Average complexity" radon.txt | sed -E 's/.*\(([^)]+)\).*/\1/'); \
	if awk -v avg=$$AVG 'BEGIN {exit !(avg > 6)}'; then \
		echo "❌ Average complexity too high ($$AVG)"; exit 1; fi; \
	echo "✅ Complexity OK (avg=$$AVG)"

test:
	$(PYTHON) -m pytest -v

coverage:
	$(PYTHON) -m pytest --cov=core --cov=adapters --cov-report=term-missing --cov-report=html --cov-branch --cov-fail-under=79

quality: lint security complexity typecheck coverage

precommit: lint typecheck security

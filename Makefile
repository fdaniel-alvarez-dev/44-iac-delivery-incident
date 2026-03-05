.PHONY: setup demo test lint clean

PYTHON ?= python3
PYTHONPATH := $(CURDIR)/src

setup:
	@$(PYTHON) -V
	@mkdir -p artifacts

demo: setup
	@PYTHONPATH="$(PYTHONPATH)" $(PYTHON) -m portfolio_proof report --inputs examples --output artifacts/report.md
	@echo "Wrote artifacts/report.md"

test: setup
	@PYTHONPATH="$(PYTHONPATH)" $(PYTHON) -m unittest discover -v -s tests

lint: setup
	@PYTHONPATH="$(PYTHONPATH)" $(PYTHON) -m compileall -q src
	@PYTHONPATH="$(PYTHONPATH)" $(PYTHON) scripts/lint.py

clean:
	@rm -rf artifacts __pycache__ .pytest_cache
	@find . -type d -name "__pycache__" -prune -exec rm -rf {} +

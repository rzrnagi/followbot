# RSG-Grasp — convenience targets. Run `make help` for the list.
.DEFAULT_GOAL := help
PYTHON ?= python3.11
VENV   ?= .venv
BIN    := $(VENV)/bin

.PHONY: help setup test lint format demo ablation clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

setup: ## Create the dedicated venv and install the package (editable, with dev extras)
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -e ".[dev]"
	@echo "\n✓ venv ready. Activate with:  source $(VENV)/bin/activate"
	@echo "  Heavy backends (Contact-GraspNet / LIBERO) are installed per-phase — see docs/SETUP.md"

test: ## Run unit tests
	$(BIN)/pytest -q

lint: ## Lint with ruff
	$(BIN)/ruff check src tests

format: ## Auto-format with ruff
	$(BIN)/ruff format src tests

demo: ## Launch the Gradio demo on the built-in toy scene
	$(BIN)/python -m rsg_grasp.demo.app --demo-scene toy

ablation: ## Run the ablation table (writes to docs/RESULTS.md inputs)
	$(BIN)/python -m rsg_grasp.eval.run_ablation

clean: ## Remove caches and build artifacts (keeps the venv)
	rm -rf build dist *.egg-info .pytest_cache .ruff_cache .mypy_cache
	find . -type d -name __pycache__ -prune -exec rm -rf {} +

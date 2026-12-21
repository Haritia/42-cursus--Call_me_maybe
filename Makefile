UV = uv run

FLAGS = --warn-return-any\
		--warn-unused-ignores\
		--ignore-missing-imports\
		--disallow-untyped-defs\
		--check-untyped-defs

VENV = .venv

export UV_PROJECT_ENVIRONMENT=$(VENV)
export UV_CACHE_DIR=./.cache
export HF_HOME=./huggingface

LLM = llm_sdk

%:
	@:

ARGS = $(filter-out run,$(MAKECMDGOALS))

ARG = $(filter-out test,$(MAKECMDGOALS))

install:
	uv sync

run:
	$(UV) python -m src $(ARGS)

run-gen:
	$(UV) python src/generator.py

lint:
	$(UV) flake8 --docstring google --exclude=$(LLM),$(VENV) .
	$(UV) mypy --exclude=$(LLM) --exclude=$(VENV) $(FLAGS) .

lint-strict:
	$(UV) flake8 --docstring google --exclude=$(LLM),$(VENV) .
	$(UV) mypy --strict --exclude=$(LLM) --exclude=$(VENV) .

debug:
	$(UV) python -m pdb src $(ARGS)

clean:
	find . -name "__pycache__" -type d | xargs rm -rf
	find . -name ".mypy_cache" -type d | xargs rm -rf
	find . -name ".cache" -type d | xargs rm -rf
	find . -name "huggingface" -type d | xargs rm -rf


fclean: clean
	rm -rf $(VENV)

test:
# 	$(UV) Tester/parser_tester.py $(ARG)
	$(UV) Work_pattern/llm_understanding/$(ARG)

.PHONY: install run debug lint lint-strict clean
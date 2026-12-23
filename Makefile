UV = uv run

FLAGS = --warn-return-any\
		--warn-unused-ignores\
		--ignore-missing-imports\
		--disallow-untyped-defs\
		--check-untyped-defs

VENV = .venv

export UV_PROJECT_ENVIRONMENT=$(VENV)
export UV_CACHE_DIR=./.uv_cache
export HF_HOME=./.cache/huggingface

LLM = llm_sdk

%:
	@:

ARGS = $(filter-out run,$(MAKECMDGOALS))

ARG = $(filter-out test,$(MAKECMDGOALS))

install:
	uv sync

run:
	$(UV) python -m src $(ARGS)

lint:
	$(UV) flake8 src/ --docstring google --exclude=$(LLM),$(VENV)
	$(UV) mypy src/ --exclude=$(LLM) --exclude=$(VENV) $(FLAGS)

lint-strict:
	$(UV) flake8 src/ --docstring google --exclude=$(LLM),$(VENV)
	$(UV) mypy src/ --strict --exclude=$(LLM) --exclude=$(VENV)

debug:
	$(UV) python -m pdb -m src $(ARGS)

clean:
	find . -name "__pycache__" -type d | xargs rm -rf
	find . -name ".mypy_cache" -type d | xargs rm -rf
	find . -name ".uv_cache" -type d | xargs rm -rf
	find . -name ".cache" -type d | xargs rm -rf
	find . -name "huggingface" -type d | xargs rm -rf

fclean: clean
	rm -rf $(VENV)

.PHONY: install run debug lint lint-strict clean
# Repository Guidelines

## Project Structure & Module Organization
This repository is a Python 3.12 project managed with `uv`. The committed code is currently minimal (`main.py`), but the intended layout is documented in [README.md](/C:/Users/USER/work/PERSONAL%20PROJECTS/SignalReach/README.md) and `docs/`.

- `src/`: main application code. Organize by pipeline stage such as `discovery/`, `crawler/`, `parser/`, `context/`, `prompts/`, and `llm/`.
- `docs/`: architecture, prompt strategy, roadmap, and coding rules.
- `tests/`: add this directory when introducing automated tests; mirror `src/` paths.
- `.venv/`: local virtual environment; do not commit changes from here.

Prefer adding new logic under `src/`, not as top-level scripts.

## Build, Test, and Development Commands
- `uv sync`: install and lock project dependencies into the local environment.
- `uv run python main.py`: run the current entry point.
- `uv run python src/main.py`: use this once the planned `src/` layout is in place.
- `uv run pytest`: run the test suite after `tests/` is added.

If you add tooling such as Ruff or mypy, document the command in `README.md` and keep it runnable through `uv run`.

## Coding Style & Naming Conventions
Use 4-space indentation, Python type hints everywhere, and small single-purpose modules. Follow the documented rules in `docs/code_guidelines.md`:

- keep files under roughly 300 lines
- prefer pure functions where practical
- use `dataclass` or Pydantic models for structured data
- use the standard `logging` module instead of `print` for application flow
- never fail silently; raise or return clear errors

Use `snake_case` for files, functions, and variables. Use descriptive module names such as `company_search.py` or `context_builder.py`.

## Testing Guidelines
There is no committed test suite yet. Add tests with `pytest` under `tests/`, using names like `test_company_search.py`. Mirror the source layout and cover parsing, crawling, and prompt-building logic with focused unit tests.

## Commit & Pull Request Guidelines
This repository has no commit history yet, so use clear imperative commit messages such as `Add sitemap fetcher` or `Implement context builder`. Keep commits scoped to one change.

Pull requests should include:
- a short summary of behavior changes
- linked issue or task context
- test evidence (`uv run pytest`) or a note explaining why tests were not added
- sample output or screenshots when changing generated proposal content

# Python
Verify versions with `fresh-docs`; follow the project's `pyproject.toml` if present.

## Tooling
- `ruff format` (formatter) + `ruff check` with at least `E,F,W,B,UP,SIM,I,C901` and `max-complexity = 10`.
- Types: `mypy --strict` or `pyright` on new modules; type hints on public functions.
- Dead code: `vulture`. Tests: `pytest`, fixtures over setup methods.

## Idioms
- Dataclasses (`frozen=True`) or pydantic models for structured data; no dicts-of-dicts across module boundaries.
- `pathlib` over `os.path`; context managers for resources; `contextlib.suppress` instead of `try/except: pass`.
- Exceptions: raise specific types, `raise ... from e` to keep the cause; never bare `except:`.
- Keep I/O at the edges: functions that compute take values, not file handles or sessions.
- No mutable default arguments; no module-level side effects at import.

# Stack: backend

This project is a Python backend with FastAPI. The foundation template defines this stack, and every backend uses it.
Follow this document for all new code. Do not replace a tool, add a second tool for the same job, or change the layout without the approval of the user. Record an approved change in `docs/decisions/`.

The versions were read on 2026-11-14 from a scaffold that passed every check. Check the current stable versions before the scaffold, and update this document with the versions that you install.

## Tools

| Part | Choice |
| --- | --- |
| Language | Python 3.14 |
| Framework | FastAPI 0.163, with Pydantic 2 |
| Server | Uvicorn |
| Settings | pydantic-settings, in `core/settings.py` |
| Database | MongoDB, with the async client of PyMongo 4 |
| Packages | uv, with `uv.lock` |
| Format and lint | Ruff |
| Types | ty |
| Unused code | vulture |
| Tests | pytest, with pytest-asyncio and httpx |

uv, Ruff, and ty come from Astral. ty was a beta release on the date above, so pin its version in `uv.lock` and read its release notes before an update.

## Scaffold

Do these steps once, on a branch.

1. Create the package: `uv init --package --python 3.14 --no-readme --vcs none .`
2. Add the framework: `uv add fastapi "uvicorn[standard]" pydantic-settings`
3. Add the tools: `uv add --dev ruff ty vulture pytest pytest-asyncio httpx`
4. Remove the `[project.scripts]` table from `pyproject.toml`, and the `main` function from `src/{package}/__init__.py`.
5. Add the tool settings below to `pyproject.toml`.
6. Keep the files that the new-project command wrote: `src/{package}/main.py`, `src/{package}/core/settings.py`, `tests/test_settings.py`, and `.env.development`. Then create the first route with its model, its service, and its test, in the layout below.
7. Run `uv run ruff format .`, then `python3 tools/quality.py check`.

```toml
[tool.ruff]
target-version = "py314"
extend-exclude = ["tools", "*.md"]

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "SIM", "S", "C4", "C90", "PIE", "RET", "RUF", "ANN"]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101"]

[tool.ruff.lint.mccabe]
max-complexity = 10

[tool.ty.src]
include = ["src", "tests"]

[tool.vulture]
paths = ["src"]
min_confidence = 60
ignore_decorators = ["@router.*", "@app.*", "@model_validator"]
ignore_names = ["model_config", "app"]
exclude = ["*/models/*"]

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"
```

Add `pymongo` with the first collection. The `unused` check rejects code that nothing uses yet.

## Layout

```text
src/{package}/
  main.py       create_app() and the app object
  api/          one <name>_router.py for each resource
  models/       Pydantic models, one file for each resource
  services/     one <name>_service.py for each resource
  database/     the MongoDB client, and one repository for each collection
  core/         settings, security, and shared errors
tests/          one test_<name>.py for each resource
```

Create a folder with its first file. Do not create an empty folder.

## Rules

- Imports point one way: `api` uses `services`, and `services` uses `database`. `models` and `core` import none of the three.
- A router calls services only. It holds no database call, and it defines no model.
- The rules of the product live in `services`.
- Every function has type hints. The `ANN` rules of Ruff reject a function without them.
- Read each setting through the `Settings` class in `core/settings.py`. Add a new setting there. Read no environment variable in other code.
- Ask `get_settings().shortcuts` at each check that development skips. Compare `app_env` nowhere else. [The environment rules](environments.md) list the shortcuts.
- Use the async client of PyMongo. Validate each document with a Pydantic model before it leaves `database`.
- Give each route a response model, and a test that calls the app through `httpx.ASGITransport`.
- vulture skips `models/`, because serialization uses the fields of a model.

## Environments

`core/settings.py` reads `APP_ENV` and `DEV_SHORTCUTS`, with case-sensitive names. A missing `APP_ENV` means production. `create_app()` reads the settings at start, so production with `DEV_SHORTCUTS` stops before it serves a request.

The dev command loads `.env.development` with `uv run --env-file`. A variable of the shell or of the server wins over the file. Keep a secret out of `.env.development`: read it from the environment of the shell. Production sets its values on the server, and loads no file.

In a test, set the values with `monkeypatch.setenv`, and build a new `Settings()`. Do not call `get_settings()` in a test, because it keeps the first result.

## Checks

| ID | Command |
| --- | --- |
| `format` | `uv run ruff format --check .` |
| `lint` | `uv run ruff check .` |
| `types` | `uv run ty check` |
| `unused` | `uv run vulture` |
| `test` | `uv run pytest` |

The `tools-` checks cover the foundation tools in `tools/`.

## Run

```bash
uv run --env-file .env.development uvicorn {package}.main:app --reload
```

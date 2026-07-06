# AGENTS.md

Rules for AI agents (Codex, Claude, Cursor, etc.) and project developers.
Follow these instructions for any code changes in this project.

---

## Code style

- Formatter: **[ruff format](https://docs.astral.sh/ruff/formatter/)** (Black-compatible) —
  not up for debate, applied to every `.py` file.
- Linter: **pylint**, configured via `.pylintrc` at the repo root — must pass with no
  errors before a task is considered done.
- Before committing, run: `uv run ruff format app/ tests/` and `uv run pylint app/`
- Lines no longer than 88 characters (ruff/Black default).
- Type hints are mandatory: annotate all function arguments and return values.

---

## Project structure

The project is modular. All executable code lives under `app/`.

```
app/
├── __init__.py
├── main.py            # Entry point — NiceGUI orchestration only, no business logic
├── schemas.py          # Pydantic schemas for all entities (chat messages, sampling params, etc.)
├── llm_client.py       # OpenAI-compatible client wrapper around the llama.cpp server
├── core/
│   ├── __init__.py
│   ├── config.py       # Settings via pydantic-settings
│   └── utils.py        # Side-effect-free helper functions
└── ui/
    ├── __init__.py
    ├── components.py    # Reusable NiceGUI components (chat bubble, settings panel, etc.)
    └── styles.py        # Theming/colors/typography constants
```

**Not allowed:**
- Putting business logic directly in `main.py`.
- Creating `.py` files outside `app/` and `tests/` without prior agreement.
- Duplicating helpers — shared functions go in `app/core/utils.py`.
- Calling the LLM HTTP API from anywhere except `app/llm_client.py`.

---

## Configuration (`app/core/config.py`)

- All settings are described as a single `pydantic-settings` model, `Settings`.
- Values come from `.env` or environment variables — see `.env.example` for the full
  list (model repo/file, context size, GPU layers, LLM server host/port, default
  sampling values).
- There is exactly one settings instance: `settings = Settings()` at the end of the
  file.

```python
# Correct way to use settings
from app.core.config import settings
```

No `os.environ.get(...)` calls or hardcoded values anywhere outside `config.py`.

---

## Data schemas (`app/schemas.py`)

- Every entity that code exchanges (chat message, sampling parameters, LLM response
  chunk, connection status, etc.) is described as a **Pydantic** model in
  `app/schemas.py`.
- Do not pass around raw `dict`s where a schema can be used instead.
- Sampling parameters (`temperature`, `top_p`, `min_p`) must have their valid ranges
  and defaults defined once in the schema (with `pydantic` field constraints), not
  re-validated ad hoc in the UI layer.

---

## Imports

Use absolute imports rooted at the `app` package:

```python
# ✅ Correct
from app.core.config import settings
from app.core.utils import safe_text
from app.schemas import ChatMessage, SamplingParams
from app.llm_client import LLMClient

# ❌ Incorrect
from core.config import settings
from .utils import safe_text
import llm_client
```

---

## Entry point

The application is started with:

```bash
uv run python -m app.main
```

`app/main.py` must contain:

```python
if __name__ == "__main__":
    main()
```

---

## Dependencies

- **uv** is the only dependency/runtime manager for this project — no bare `pip`,
  `poetry`, or `conda`.
- Add a dependency: `uv add <package>` (or `uv add --group dev <package>` for
  dev-only tools).
- Install everything: `uv sync`
- Never edit `uv.lock` by hand.

---

## Docker

- The `app` service must run via the `Dockerfile` using `uv` internally (no `pip
  install` inside the image).
- Any new environment variable read by `config.py` must also be added to
  `.env.example` and to the relevant service in `docker-compose.yml`.
- Do not hardcode the LLM server URL — it must come from `settings` and default to
  the `llm` service's name on the Docker network (e.g. `http://llm:8080`).

---

## Tests

- Tests live in `tests/`, split into `tests/unit/` and `tests/integration/`; files
  are named `test_*.py`.
- **Any new functionality** must come with a test.
- Run everything: `uv run pytest tests/`
- Run only unit tests (fast, no network, no Docker): `uv run pytest tests/unit`
- Run only integration tests (talk to a real/lightweight `llm` server):
  `uv run pytest tests/integration -m integration`
- For unit tests, mock the HTTP calls to the LLM server (`unittest.mock`,
  `pytest-mock`, or `respx`/`httpx` mock transport) — never hit a real model or the
  network in a unit test.
- Integration tests may assume a running `llm` service (e.g. via `docker compose
  up -d llm`) and should be marked with `@pytest.mark.integration`.

```python
# Example unit test shape
def test_sampling_params_clamps_temperature_to_valid_range():
    ...
```

---

## Linting & CI

- `.pylintrc` at the repo root is the single source of truth for lint rules — do not
  add inline `# pylint: disable=...` to work around a real issue; fix the code
  instead, unless the rule genuinely doesn't apply (then disable narrowly, at the
  line, with a short comment explaining why).
- CI (`.github/workflows/lint.yml` and `test.yml`) must pass before a task is
  considered complete. Run the same commands locally first:
  `uv run pylint app/` and `uv run pytest tests/unit --cov=app`

---

## UI conventions

- All user-facing copy (labels, tooltips, error messages) stays short and
  plain-language — this is a minimal-setup app, not a config editor. A tooltip is one
  short sentence, not a paragraph.
- Only three sampling controls are exposed in the settings panel: temperature,
  top-p, min-p. Do not add more knobs (e.g. repeat penalty, seed) to the main UI
  without discussing it first — if needed, they belong behind an "advanced" toggle.
- Styling constants (colors, spacing, fonts) live in `app/ui/styles.py`, not
  scattered as inline literals across components.

---

## README

- On **any** change to app behavior, configuration, or structure, update
  `README.md` in the same commit.
- The "Configuration" section in the README must reflect the current fields of
  `Settings`.
- The README's hardware-assumptions note (16GB RAM / 2GB VRAM, default model) must
  stay accurate if the default model or GPU-layer settings change.

---

## Checklist before finishing a task

- [ ] Code formatted: `uv run ruff format app/ tests/`
- [ ] Lint passes: `uv run pylint app/`
- [ ] Types are annotated everywhere
- [ ] New functionality is covered by tests: `uv run pytest tests/`
- [ ] `README.md` updated if needed
- [ ] Imports are of the form `from app.* import ...`
- [ ] No hardcoded values — everything goes through `settings`
- [ ] No LLM HTTP calls outside `app/llm_client.py`
- [ ] Any new env var is reflected in `.env.example` and `docker-compose.yml`

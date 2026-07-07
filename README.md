# local-llm-chat

![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white)
![uv managed](https://img.shields.io/badge/dependencies-uv-654FF0?logo=uv&logoColor=white)
![ruff format](https://img.shields.io/badge/format-ruff-D7FF64?logo=ruff&logoColor=111111)
[![Lint](https://github.com/kodokunoaki/local-llm-chat/actions/workflows/lint.yml/badge.svg)](https://github.com/kodokunoaki/local-llm-chat/actions/workflows/lint.yml)
[![Tests](https://github.com/kodokunoaki/local-llm-chat/actions/workflows/test.yml/badge.svg)](https://github.com/kodokunoaki/local-llm-chat/actions/workflows/test.yml)

A local web chat app for an OpenAI-compatible `llama.cpp` server. The app service is
a NiceGUI Python UI, and the model service is the official `llama.cpp` server image
running Qwen2.5-3B-Instruct GGUF by default. Assistant responses stream into
markdown-formatted chat bubbles, including readable code blocks. The app shell stays
fixed to the browser window while the chat transcript scrolls internally, and
auto-scroll can be toggled while the model responds.

## UI overview

![local-llm-chat overview](docs/screenshots/chat-overview.png)

The main view keeps local sampling controls beside a streaming chat transcript, with
model status and quick refresh/clear actions in the top bar.

![Settings panel](docs/screenshots/settings-panel.png)

The settings rail exposes the three default sampling controls and a simple
auto-scroll toggle.

## Prerequisites

- Docker and Docker Compose
- `uv` for local Python development
- Optional: NVIDIA Container Toolkit for GPU offload

The default setup targets a hobby workstation with about 16GB system RAM and a 2GB
VRAM GPU. Qwen2.5-3B-Instruct Q4_K_M is the default because it is small enough for
that class of machine while still being a useful instruction model. The default
context size is 4096, and the default GPU layer count is 18 as a conservative partial
offload. If the model does not fit your GPU, lower `LLM_GPU_LAYERS`.

## Run With Docker

```bash
cp .env.example .env
docker compose up --build
```

Open <http://localhost:8080>.

The first model start downloads the GGUF file through `llama.cpp`'s Hugging Face
loader and caches it in the `model-cache` Docker volume. Later rebuilds reuse that
cache. The app starts while the model is still loading and shows connection status
until `llama.cpp` is ready.

Docker publishes both the app and raw LLM ports on `127.0.0.1` by default, so the
services are reachable from this machine without being exposed to the rest of your
network.

The Compose file defaults to `ghcr.io/ggml-org/llama.cpp:server-cuda` and includes an
NVIDIA GPU reservation. On a CPU-only machine, set these values in `.env`:

```bash
LLM_IMAGE=ghcr.io/ggml-org/llama.cpp:server
LLM_GPU_LAYERS=0
```

## Configuration

All app settings are read by `app.core.config.Settings` from `.env` or environment
variables.

| Variable | Default | Purpose |
| --- | --- | --- |
| `APP_HOST` | `0.0.0.0` | NiceGUI bind host inside the container or local process. |
| `APP_PORT` | `8080` | NiceGUI port. |
| `LLM_BASE_URL` | `http://llm:8080/v1` | OpenAI-compatible base URL. |
| `LLM_API_KEY` | `local-llm-chat` | Placeholder key required by the OpenAI SDK. |
| `LLM_REQUEST_TIMEOUT_SECONDS` | `120` | Client timeout for model calls. |
| `MODEL_REPO` | `Qwen/Qwen2.5-3B-Instruct-GGUF` | Hugging Face GGUF repository. |
| `MODEL_FILE` | `qwen2.5-3b-instruct-q4_k_m.gguf` | GGUF file loaded by `llama.cpp`. |
| `MODEL_NAME` | `Qwen2.5-3B-Instruct Q4_K_M` | Display/client model name. |
| `LLM_CONTEXT_SIZE` | `4096` | Context size passed to `llama.cpp`. |
| `LLM_GPU_LAYERS` | `18` | GPU-offloaded layer count. Use `0` for CPU-only. |
| `LLM_HOST_PORT` | `8081` | Host port for the raw `llm` service. |
| `DEFAULT_TEMPERATURE` | `0.7` | Initial temperature slider value. |
| `DEFAULT_TOP_P` | `0.9` | Initial top-p slider value. |
| `DEFAULT_MIN_P` | `0.05` | Initial min-p slider value. |

## Local Development

```bash
uv sync --all-groups
uv run python -m app.main
```

Common tasks are available through `make`:

```bash
make install
make run
make lint
make test
make docker-up
make docker-down
```

## Tests And Lint

Unit tests do not hit a real model:

```bash
uv run ruff format app/ tests/
uv run pylint app/
uv run pytest tests/unit --cov=app
```

Integration tests are marked with `@pytest.mark.integration` and skipped unless you
opt in. Start a compatible server first, then run:

```bash
RUN_LLM_INTEGRATION=1 uv run pytest tests/integration -m integration
```

CI runs formatting, pylint, and unit tests with coverage. Integration tests are
documented but disabled in CI by default because downloading a full 3B GGUF model is
slow and hardware-dependent.

## Project Layout

```text
app/
  main.py
  schemas.py
  llm_client.py
  core/
    config.py
    utils.py
  ui/
    components.py
    styles.py
tests/
  unit/
  integration/
```

`app/main.py` only wires NiceGUI together. Model HTTP calls are isolated in
`app/llm_client.py`, settings live in `app/core/config.py`, and shared UI styling
constants live in `app/ui/styles.py`.

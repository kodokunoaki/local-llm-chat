FROM ghcr.io/astral-sh/uv:0.5.14 AS uv

FROM python:3.12-slim AS builder
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never
WORKDIR /workspace
COPY --from=uv /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY app ./app
RUN uv sync --frozen --no-dev

FROM python:3.12-slim
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1
WORKDIR /app
RUN addgroup --system appuser && adduser --system --ingroup appuser appuser
COPY --from=builder --chown=appuser:appuser /workspace/.venv ./.venv
COPY --chown=appuser:appuser app ./app
USER appuser
EXPOSE 8080
CMD ["python", "-m", "app.main"]

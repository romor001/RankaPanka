# RankaPanka — Webservice: docling + Quarto + quarto-scientific-writing
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    RANKAPANKA_DATA_DIR=/data

# Quarto als festes Release (amd64)
ARG QUARTO_VERSION=1.9.36
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl \
 && curl -fsSL -o /tmp/quarto.deb \
    "https://github.com/quarto-dev/quarto-cli/releases/download/v${QUARTO_VERSION}/quarto-${QUARTO_VERSION}-linux-amd64.deb" \
 && apt-get install -y --no-install-recommends /tmp/quarto.deb \
 && rm -f /tmp/quarto.deb \
 && rm -rf /var/lib/apt/lists/* \
 && quarto --version

# uv
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /uvx /bin/

WORKDIR /app

# Abhängigkeiten zuerst, damit dieser Layer im Cache bleibt (Paket folgt nach dem COPY)
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project

# Anwendung, Erweiterung und Fixtures für das Vorwärmen
COPY rankapanka ./rankapanka
COPY _extensions ./_extensions
COPY scripts/prewarm.py ./scripts/prewarm.py
COPY tests/fixtures/beispiel.docx tests/fixtures/beispiel.pdf ./tests/fixtures/
RUN uv sync --frozen --no-dev

# docling-Modelle (Layout, TableFormer) ins Abbild laden
RUN /app/.venv/bin/python scripts/prewarm.py

RUN mkdir -p /data
EXPOSE 8000

CMD ["/app/.venv/bin/uvicorn", "--factory", "rankapanka.app:create_app", "--host", "0.0.0.0", "--port", "8000"]

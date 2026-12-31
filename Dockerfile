FROM python:3.12-slim

# System dependencies for MoviePy/ffmpeg and studio text rendering
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    fonts-noto-core \
    && rm -rf /var/lib/apt/lists/*

# Install uv for fast, reproducible Python dependency management
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

ENV UV_LINK_MODE=copy \
    REMBG_HOME=/cache/rembg

# Install dependencies first for better Docker layer caching
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

COPY src ./src

CMD ["uv", "run", "--no-sync", "python", "-m", "src.main"]

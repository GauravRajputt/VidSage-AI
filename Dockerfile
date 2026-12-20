FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    build-essential \
    libgomp1 \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install Deno for YouTube extraction
COPY --from=denoland/deno:bin /deno /usr/local/bin/deno

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy dependencies
COPY requirements.txt .

# Install CPU-only PyTorch
RUN uv pip install --system \
    torch \
    --index-url https://download.pytorch.org/whl/cpu

# Install project dependencies
RUN uv pip install --system -r requirements.txt

# Create application user
RUN useradd -m -u 1000 appuser \
    && chown appuser:appuser /app

# Copy project files
COPY --chown=appuser:appuser . .

USER appuser

ENV HOME=/home/appuser
ENV PORT=8000

EXPOSE 8000

# Start FastAPI
CMD ["sh", "-c", "exec python -m uvicorn web:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
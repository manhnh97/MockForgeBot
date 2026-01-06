FROM python:3.13-slim

WORKDIR /app

# Install build tools and curl for healthchecks (needed to compile tgcrypto)
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        curl \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

WORKDIR /app/app

# Default command (can be overridden in docker-compose)
CMD ["python", "bot.py"]


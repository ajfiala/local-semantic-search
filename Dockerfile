FROM ghcr.io/astral-sh/uv:python3.13-bookworm

WORKDIR /app

RUN apt-get update && apt-get install -y postgresql-client

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY . .

COPY docker-entrypoint.sh /docker-entrypoint.sh
RUN chmod +x /docker-entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/docker-entrypoint.sh"]

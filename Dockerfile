FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml uv.lock ./
RUN pip install uv && uv sync --frozen

COPY cli ./cli
COPY data ./data
COPY api.py ./

RUN mkdir -p cache documents uploads

EXPOSE 3000

CMD ["uv", "run", "uvicorn", "api:app", "--host", "0.0.0.0", "--port", "3000"]
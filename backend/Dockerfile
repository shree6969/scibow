FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

RUN pip install poetry

COPY pyproject.toml poetry.lock ./
RUN poetry config virtualenvs.create false && \
    poetry install --without dev --no-interaction --no-ansi

COPY backend/ ./backend/
COPY data/ ./data/

ENV PYTHONPATH=/app
ENV DB_HOST=mongodb
ENV DB_PORT=27017
ENV DB_NAME=scibow
ENV CORS_ORIGINS=http://localhost:5173,http://localhost:3000,http://localhost

EXPOSE 8000

CMD ["poetry", "run", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]


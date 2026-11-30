FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DISABLE_CONTENT_LOGGING=true \
    HOST=0.0.0.0 \
    PORT=8000

COPY pyproject.toml README.md LICENSE ./
COPY src ./src

RUN python -m pip install --no-cache-dir ".[server]"

EXPOSE 8000

CMD ["my_legal_assitant", "serve", "--host", "0.0.0.0", "--port", "8000"]

# Stage 1: Build & Test
FROM python:3.11-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY tox.ini .
COPY src ./src
COPY tests ./tests
ENV PYTHONPATH=/app
RUN tox

# Stage 2: Production
FROM python:3.11-slim
WORKDIR /app
# העתקה של ה-requirements שוב והתקנה נקייה בשלב הסופי
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/
COPY tests/ tests/
COPY docker-compose.yml docker-compose.yml
COPY gateway/ gateway/
COPY services/ services/

CMD ["pytest", "tests/", "-m", "not contract", "-v", "--tb=short"]

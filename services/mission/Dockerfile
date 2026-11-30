FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY src/mission/ src/mission/
COPY src/__init__.py src/__init__.py

ENV UVICORN_HOST=0.0.0.0
ENV UVICORN_PORT=8000

CMD sh -c "uvicorn src.mission.app:app --host $UVICORN_HOST --port $UVICORN_PORT"

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Upgrade vulnerable operating system package
RUN apt-get update && \
    apt-get install -y --only-upgrade libzstd1 libssl3t64 openssl openssl-provider-legacy && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /srv

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt && \
    useradd --uid 10001 --create-home fleetops

COPY app ./app

USER 10001

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]


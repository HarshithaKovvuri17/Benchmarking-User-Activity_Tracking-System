FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY generator/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code later
COPY . .

CMD ["tail", "-f", "/dev/null"]

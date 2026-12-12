FROM python:3.12-slim

WORKDIR /app

# requirements first, code second: Docker caches the pip step
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Render sets $PORT; on the laptop it is 8000
CMD ["sh", "-c", "fastapi run main.py --port ${PORT:-8000}"]

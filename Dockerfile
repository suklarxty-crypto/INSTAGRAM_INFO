FROM python:3.12-slim

# System dependencies install karein jo Playwright ko chahiye
RUN apt-get update && apt-get install -y \
    libnss3 \
    libnspr4 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libxkbcommon0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libpango-1.0-0 \
    libcairo2 \
    libasound2 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Playwright browser install karein
RUN playwright install chromium

COPY . .

# Render automatically PORT environment variable set karta hai
CMD uvicorn main:app --host 0.0.0.0 --port $PORT

FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY ../../shared /app/shared
COPY . /app/services/market
ENV PYTHONPATH=/app
CMD ["uvicorn", "services.market.app.main:app", "--host", "0.0.0.0", "--port", "8003"]

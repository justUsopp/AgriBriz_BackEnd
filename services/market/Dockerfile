FROM python:3.11-slim

WORKDIR /app

# Dépendances Python
COPY services/market/requirements.txt /app/services/market/requirements.txt
RUN pip install --no-cache-dir -r /app/services/market/requirements.txt

# Copier le code partagé et le service
COPY shared/ /app/shared/
COPY services/market/ /app/services/market/

ENV PYTHONPATH=/app

EXPOSE 8003

CMD ["uvicorn", "services.market.app.main:app", "--host", "0.0.0.0", "--port", "8003"]

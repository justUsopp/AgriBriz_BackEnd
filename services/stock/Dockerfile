FROM python:3.11-slim

WORKDIR /app

# Dépendances Python
COPY services/stock/requirements.txt /app/services/stock/requirements.txt
RUN pip install --no-cache-dir -r /app/services/stock/requirements.txt

# Copier le code partagé et le service
COPY shared/ /app/shared/
COPY services/stock/ /app/services/stock/

ENV PYTHONPATH=/app

EXPOSE 8007

CMD ["uvicorn", "services.stock.app.main:app", "--host", "0.0.0.0", "--port", "8007"]

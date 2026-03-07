FROM python:3.11-slim

WORKDIR /app

# Dépendances Python
COPY services/finance/requirements.txt /app/services/finance/requirements.txt
RUN pip install --no-cache-dir -r /app/services/finance/requirements.txt

# Copier le code partagé et le service
COPY shared/ /app/shared/
COPY services/finance/ /app/services/finance/

ENV PYTHONPATH=/app

EXPOSE 8002

CMD ["uvicorn", "services.finance.app.main:app", "--host", "0.0.0.0", "--port", "8002"]

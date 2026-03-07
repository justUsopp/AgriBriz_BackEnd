FROM python:3.11-slim

WORKDIR /app

# Dépendances Python
COPY services/sector/requirements.txt /app/services/sector/requirements.txt
RUN pip install --no-cache-dir -r /app/services/sector/requirements.txt

# Copier le code partagé et le service
COPY shared/ /app/shared/
COPY services/sector/ /app/services/sector/

ENV PYTHONPATH=/app

EXPOSE 8004

CMD ["uvicorn", "services.sector.app.main:app", "--host", "0.0.0.0", "--port", "8004"]

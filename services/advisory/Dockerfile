FROM python:3.11-slim

WORKDIR /app

# Dépendances Python
COPY services/advisory/requirements.txt /app/services/advisory/requirements.txt
RUN pip install --no-cache-dir -r /app/services/advisory/requirements.txt

# Copier le code partagé et le service
COPY shared/ /app/shared/
COPY services/advisory/ /app/services/advisory/

ENV PYTHONPATH=/app

EXPOSE 8006

CMD ["uvicorn", "services.advisory.app.main:app", "--host", "0.0.0.0", "--port", "8006"]

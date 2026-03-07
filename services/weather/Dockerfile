FROM python:3.11-slim

WORKDIR /app

# Dépendances Python
COPY services/weather/requirements.txt /app/services/weather/requirements.txt
RUN pip install --no-cache-dir -r /app/services/weather/requirements.txt

# Copier le code partagé et le service
COPY shared/ /app/shared/
COPY services/weather/ /app/services/weather/

ENV PYTHONPATH=/app

EXPOSE 8009

CMD ["uvicorn", "services.weather.app.main:app", "--host", "0.0.0.0", "--port", "8009"]

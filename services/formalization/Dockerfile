FROM python:3.11-slim

WORKDIR /app

# Dépendances Python
COPY services/formalization/requirements.txt /app/services/formalization/requirements.txt
RUN pip install --no-cache-dir -r /app/services/formalization/requirements.txt

# Copier le code partagé et le service
COPY shared/ /app/shared/
COPY services/formalization/ /app/services/formalization/

ENV PYTHONPATH=/app

EXPOSE 8005

CMD ["uvicorn", "services.formalization.app.main:app", "--host", "0.0.0.0", "--port", "8005"]

FROM python:3.11-slim

WORKDIR /app

# Dépendances Python
COPY services/contact/requirements.txt /app/services/contact/requirements.txt
RUN pip install --no-cache-dir -r /app/services/contact/requirements.txt

# Copier le code partagé et le service
COPY shared/ /app/shared/
COPY services/contact/ /app/services/contact/

ENV PYTHONPATH=/app

EXPOSE 8008

CMD ["uvicorn", "services.contact.app.main:app", "--host", "0.0.0.0", "--port", "8008"]

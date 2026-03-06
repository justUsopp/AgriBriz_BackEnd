FROM python:3.11-slim

WORKDIR /app

# Dépendances système
RUN apt-get update && apt-get install -y --no-install-recommends gcc && \
    rm -rf /var/lib/apt/lists/*

# Installer les dépendances Python
COPY services/auth/requirements.txt /app/services/auth/requirements.txt
RUN pip install --no-cache-dir -r /app/services/auth/requirements.txt

# Copier le code partagé et le service
COPY shared/ /app/shared/
COPY services/auth/ /app/services/auth/

ENV PYTHONPATH=/app

EXPOSE 8001

CMD ["uvicorn", "services.auth.app.main:app", "--host", "0.0.0.0", "--port", "8001"]

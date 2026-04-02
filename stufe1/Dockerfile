# Basis-Image: schlankes Python 3.12
FROM python:3.12-slim

# Arbeitsverzeichnis im Container
WORKDIR /app

# Erst nur requirements kopieren (Docker Layer Caching nutzen)
COPY app/requirements.txt .

# Abhängigkeiten installieren
RUN pip install --no-cache-dir -r requirements.txt

# App-Code kopieren
COPY app/ .

# Umgebungsvariable (überschreibbar beim docker run)
ENV APP_NAME="Notiz API"

# Port freigeben
EXPOSE 8000

# App starten
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

# Docker Mini Project

Kleines Lernprojekt um Docker-Grundlagen praktisch zu üben.

## Struktur

```
docker-mini-project/
├── stufe1/        # Single Container – FastAPI App
└── stufe2/        # Multi Container – FastAPI + Redis + docker-compose
```

---

## Stufe 1 – Single Container

**Lernziele:** Dockerfile schreiben, Image bauen, Container starten, Port-Mapping, Umgebungsvariablen

### Starten

```bash
cd stufe1

# Image bauen
docker build -t notiz-api .

# Container starten
docker run -d -p 8000:8000 --name notiz-api notiz-api

# API testen
curl http://localhost:8000/notizen
```

### Nützliche Befehle

```bash
docker ps                          # laufende Container
docker logs notiz-api              # Logs anzeigen
docker stop notiz-api              # Container stoppen
docker rm notiz-api                # Container löschen
docker images                      # lokale Images
docker rmi notiz-api               # Image löschen
```

### Endpunkte

| Method | URL | Beschreibung |
|--------|-----|-------------|
| GET | `/notizen` | Alle Notizen abrufen |
| POST | `/notizen` | Neue Notiz erstellen |
| GET | `/notizen/{id}` | Einzelne Notiz abrufen |
| DELETE | `/notizen/{id}` | Notiz löschen |

---

## Stufe 2 – Multi Container

**Lernziele:** docker-compose, Container-Netzwerke, Volumes, Service-Kommunikation

### Starten

```bash
cd stufe2

# Alle Services starten
docker compose up -d

# Logs verfolgen
docker compose logs -f

# API testen
curl http://localhost:8000/notizen

# Alle Services stoppen
docker compose down

# Services stoppen + Volumes löschen (Daten weg)
docker compose down -v
```

### Services

| Service | Port | Beschreibung |
|---------|------|-------------|
| `api` | 8000 | FastAPI Notizen-API |
| `redis` | 6379 | Redis (Datenspeicher, intern) |

---

## Technischer Stack

- **Python 3.12** + **FastAPI**
- **Redis** (Stufe 2)
- **Docker** + **docker-compose**

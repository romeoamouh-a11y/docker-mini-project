from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import redis
import json
import os

app = FastAPI(title="Notiz API", description="Stufe 2 – Multi Container mit Redis")

# Redis-Verbindung – Hostname kommt aus Umgebungsvariable (docker-compose setzt das)
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

COUNTER_KEY = "notiz:counter"


class NotizErstellen(BaseModel):
    titel: str
    inhalt: str


class Notiz(BaseModel):
    id: int
    titel: str
    inhalt: str


@app.get("/")
def root():
    return {
        "app": "Notiz API",
        "stufe": 2,
        "speicher": "Redis",
        "redis_host": REDIS_HOST,
    }


@app.get("/notizen", response_model=list[Notiz])
def alle_notizen():
    keys = r.keys("notiz:item:*")
    result = []
    for key in sorted(keys):
        data = r.get(key)
        if data:
            result.append(json.loads(data))
    return result


@app.post("/notizen", response_model=Notiz, status_code=201)
def notiz_erstellen(data: NotizErstellen):
    notiz_id = r.incr(COUNTER_KEY)
    notiz = {"id": notiz_id, "titel": data.titel, "inhalt": data.inhalt}
    r.set(f"notiz:item:{notiz_id}", json.dumps(notiz))
    return notiz


@app.get("/notizen/{notiz_id}", response_model=Notiz)
def notiz_abrufen(notiz_id: int):
    data = r.get(f"notiz:item:{notiz_id}")
    if not data:
        raise HTTPException(status_code=404, detail="Notiz nicht gefunden")
    return json.loads(data)


@app.delete("/notizen/{notiz_id}", status_code=204)
def notiz_loeschen(notiz_id: int):
    deleted = r.delete(f"notiz:item:{notiz_id}")
    if not deleted:
        raise HTTPException(status_code=404, detail="Notiz nicht gefunden")

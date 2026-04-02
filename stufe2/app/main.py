from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import redis
import json
import os
from datetime import datetime, timezone

app = FastAPI(title="Notizen App")

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

COUNTER_KEY = "notiz:counter"


# ── Models ────────────────────────────────────────────────────────────

class NotizErstellen(BaseModel):
    titel: str
    inhalt: str
    tags: list[str] = []
    farbe: str = "default"
    angeheftet: bool = False


class NotizAktualisieren(BaseModel):
    titel: Optional[str] = None
    inhalt: Optional[str] = None
    tags: Optional[list[str]] = None
    farbe: Optional[str] = None
    angeheftet: Optional[bool] = None


class Notiz(BaseModel):
    id: int
    titel: str
    inhalt: str
    tags: list[str]
    farbe: str
    angeheftet: bool
    erstellt_am: str
    geaendert_am: str


# ── Helpers ───────────────────────────────────────────────────────────

def jetzt() -> str:
    return datetime.now(timezone.utc).isoformat()


def notiz_laden(notiz_id: int) -> dict:
    data = r.get(f"notiz:item:{notiz_id}")
    if not data:
        raise HTTPException(status_code=404, detail="Notiz nicht gefunden")
    return json.loads(data)


def notiz_speichern(notiz: dict):
    r.set(f"notiz:item:{notiz['id']}", json.dumps(notiz))


# ── API Routes ────────────────────────────────────────────────────────

@app.get("/api/notizen", response_model=list[Notiz])
def alle_notizen(
    search: Optional[str] = Query(None),
    tag: Optional[str] = Query(None),
):
    keys = r.keys("notiz:item:*")
    result = []
    for key in sorted(keys, key=lambda k: int(k.split(":")[-1])):
        data = r.get(key)
        if not data:
            continue
        notiz = json.loads(data)

        if search:
            s = search.lower()
            if s not in notiz["titel"].lower() and s not in notiz["inhalt"].lower():
                continue

        if tag and tag not in notiz.get("tags", []):
            continue

        result.append(notiz)

    # Angeheftete Notizen oben
    result.sort(key=lambda n: (not n["angeheftet"], n["erstellt_am"]))
    return result


@app.post("/api/notizen", response_model=Notiz, status_code=201)
def notiz_erstellen(data: NotizErstellen):
    notiz_id = r.incr(COUNTER_KEY)
    jetzt_str = jetzt()
    notiz = {
        "id": notiz_id,
        "titel": data.titel,
        "inhalt": data.inhalt,
        "tags": data.tags,
        "farbe": data.farbe,
        "angeheftet": data.angeheftet,
        "erstellt_am": jetzt_str,
        "geaendert_am": jetzt_str,
    }
    notiz_speichern(notiz)
    return notiz


@app.get("/api/notizen/{notiz_id}", response_model=Notiz)
def notiz_abrufen(notiz_id: int):
    return notiz_laden(notiz_id)


@app.put("/api/notizen/{notiz_id}", response_model=Notiz)
def notiz_aktualisieren(notiz_id: int, data: NotizAktualisieren):
    notiz = notiz_laden(notiz_id)
    if data.titel is not None:
        notiz["titel"] = data.titel
    if data.inhalt is not None:
        notiz["inhalt"] = data.inhalt
    if data.tags is not None:
        notiz["tags"] = data.tags
    if data.farbe is not None:
        notiz["farbe"] = data.farbe
    if data.angeheftet is not None:
        notiz["angeheftet"] = data.angeheftet
    notiz["geaendert_am"] = jetzt()
    notiz_speichern(notiz)
    return notiz


@app.delete("/api/notizen/{notiz_id}", status_code=204)
def notiz_loeschen(notiz_id: int):
    deleted = r.delete(f"notiz:item:{notiz_id}")
    if not deleted:
        raise HTTPException(status_code=404, detail="Notiz nicht gefunden")


@app.get("/api/tags")
def alle_tags():
    keys = r.keys("notiz:item:*")
    tags: set[str] = set()
    for key in keys:
        data = r.get(key)
        if data:
            notiz = json.loads(data)
            tags.update(notiz.get("tags", []))
    return sorted(tags)


# ── Static Files & Frontend ───────────────────────────────────────────

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def index():
    return FileResponse("static/index.html")

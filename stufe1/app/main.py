from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import os

app = FastAPI(title="Notiz API", description="Stufe 1 – Single Container")

APP_NAME = os.getenv("APP_NAME", "Notiz API")

# In-memory Speicher (Daten gehen beim Neustart verloren – bewusst für Stufe 1)
notizen: dict[int, dict] = {}
counter: int = 0


class NotizErstellen(BaseModel):
    titel: str
    inhalt: str


class Notiz(BaseModel):
    id: int
    titel: str
    inhalt: str


@app.get("/")
def root():
    return {"app": APP_NAME, "stufe": 1, "info": "In-memory Speicher"}


@app.get("/notizen", response_model=list[Notiz])
def alle_notizen():
    return list(notizen.values())


@app.post("/notizen", response_model=Notiz, status_code=201)
def notiz_erstellen(data: NotizErstellen):
    global counter
    counter += 1
    notiz = {"id": counter, "titel": data.titel, "inhalt": data.inhalt}
    notizen[counter] = notiz
    return notiz


@app.get("/notizen/{notiz_id}", response_model=Notiz)
def notiz_abrufen(notiz_id: int):
    if notiz_id not in notizen:
        raise HTTPException(status_code=404, detail="Notiz nicht gefunden")
    return notizen[notiz_id]


@app.delete("/notizen/{notiz_id}", status_code=204)
def notiz_loeschen(notiz_id: int):
    if notiz_id not in notizen:
        raise HTTPException(status_code=404, detail="Notiz nicht gefunden")
    del notizen[notiz_id]

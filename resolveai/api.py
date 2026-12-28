import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .agent import resolve
from .knowledge import DOCS

app = FastAPI(title="ResolveAI", version="0.1.0")


class Request(BaseModel):
    question: str = Field(min_length=1, max_length=3000)
    live: bool = False


@app.get("/")
def home():
    return FileResponse(Path(__file__).resolve().parents[1] / "static/index.html")


@app.get("/health")
def health():
    return {"status": "ok", "live_enabled": os.getenv("RESOLVEAI_ENABLE_LIVE") == "1"}


@app.get("/docs-source/{key}")
def source(key: str):
    if key not in DOCS:
        raise HTTPException(404, "Unknown source")
    return {"id": key, "title": DOCS[key][0], "text": DOCS[key][1]}


@app.post("/resolve")
def answer(req: Request):
    if req.live and os.getenv("RESOLVEAI_ENABLE_LIVE") != "1":
        raise HTTPException(403, "Live calls disabled on server")
    try:
        return resolve(req.question, req.live)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc

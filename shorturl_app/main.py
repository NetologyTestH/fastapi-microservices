import os
import secrets
import sqlite3
import string
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from starlette.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

DB_DIR = os.environ.get("DB_DIR", "/app/data")
DB_PATH = os.path.join(DB_DIR, "shorturls.db")
ALPHABET = string.ascii_letters + string.digits
SHORT_LENGTH = 6


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Short URL Service", lifespan=lifespan)


class ShortenRequest(BaseModel):
    url: HttpUrl


class ShortenResponse(BaseModel):
    short_url: str
    short_id: str
    original_url: str


class StatsResponse(BaseModel):
    short_id: str
    original_url: str
    clicks: int


def get_connection() -> sqlite3.Connection:
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS shorturls (
                short_id TEXT PRIMARY KEY,
                original_url TEXT NOT NULL,
                clicks INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def generate_short_id(conn: sqlite3.Connection) -> str:
    while True:
        short_id = "".join(secrets.choice(ALPHABET) for _ in range(SHORT_LENGTH))
        exists = conn.execute(
            "SELECT 1 FROM shorturls WHERE short_id = ?", (short_id,)
        ).fetchone()
        if exists is None:
            return short_id


@app.post("/shorten", response_model=ShortenResponse, status_code=201)
def shorten(payload: ShortenRequest) -> ShortenResponse:
    original_url = str(payload.url)
    conn = get_connection()
    try:
        existing = conn.execute(
            "SELECT short_id FROM shorturls WHERE original_url = ?", (original_url,)
        ).fetchone()
        if existing is not None:
            short_id = existing["short_id"]
        else:
            short_id = generate_short_id(conn)
            conn.execute(
                "INSERT INTO shorturls (short_id, original_url) VALUES (?, ?)",
                (short_id, original_url),
            )
            conn.commit()
    finally:
        conn.close()
    return ShortenResponse(
        short_url=f"/{short_id}", short_id=short_id, original_url=original_url
    )


@app.get("/{short_id}")
def redirect(short_id: str) -> RedirectResponse:
    if short_id == "docs":
        raise HTTPException(status_code=404, detail="Short link not found")
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT original_url FROM shorturls WHERE short_id = ?", (short_id,)
        ).fetchone()
        if row is not None:
            conn.execute(
                "UPDATE shorturls SET clicks = clicks + 1 WHERE short_id = ?",
                (short_id,),
            )
            conn.commit()
    finally:
        conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Short link not found")
    return RedirectResponse(url=row["original_url"], status_code=301)


@app.get("/stats/{short_id}", response_model=StatsResponse)
def stats(short_id: str) -> StatsResponse:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT short_id, original_url, clicks FROM shorturls WHERE short_id = ?",
            (short_id,),
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Short link not found")
    return StatsResponse(
        short_id=row["short_id"],
        original_url=row["original_url"],
        clicks=row["clicks"],
    )
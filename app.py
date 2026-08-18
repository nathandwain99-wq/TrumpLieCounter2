from fastapi import FastAPI  # type: ignore
from starlette.responses import FileResponse  # type: ignore
import sqlite3

from database import initialize_database, get_total

app = FastAPI(title="Trump False Claim Counter")

initialize_database()

DATABASE = "trump_counter.db"


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.get("/count")
def count():
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT quote, source, url
        FROM claims
        ORDER BY id DESC
        LIMIT 1
    """)

    latest = cursor.fetchone()

    connection.close()

    result = {
        "total": get_total(),
        "latest": None
    }

    if latest:
        result["latest"] = {
            "title": latest[0],
            "source": latest[1],
            "url": latest[2]
        }

    return result
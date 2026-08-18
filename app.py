from fastapi import FastAPI  # type: ignore
from starlette.responses import FileResponse  # type: ignore

from database import (
    initialize_database,
    get_total,
    get_latest_claim
)

app = FastAPI(title="Trump False Claim Counter")

initialize_database()


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.get("/count")
def count():

    latest = get_latest_claim()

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
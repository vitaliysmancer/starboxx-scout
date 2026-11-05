from fastapi import FastAPI

from app.db import check_connection

app = FastAPI(title="Starboxx Scout")


@app.get("/health")
def health():
    check_connection()
    return {"status": "ok"}
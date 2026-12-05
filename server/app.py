"""Minimal SmartHealth knowledge-base server."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse

app = FastAPI(title="SmartHealth Server", version="0.1.0")

DATA_FILE = Path(__file__).parent.parent / "data" / "devices.json"


@app.get("/")
def root():
    return {"service": "smarthealth-server", "status": "ok"}


@app.get("/devices.json")
def get_devices():
    """Return the full device knowledge base."""
    if not DATA_FILE.exists():
        return JSONResponse({"error": "database not found"}, status_code=404)
    return FileResponse(DATA_FILE, media_type="application/json")


@app.get("/query/{model}")
def query_model(model: str):
    """Simple lookup by model name (placeholder)."""
    # TODO: load JSON and search for matching model
    return {
        "model": model,
        "found": False,
        "message": "Lookup not implemented yet",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)

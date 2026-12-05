# SmartHealth Server

Minimal server that serves the device knowledge base and can later enrich it with AI.

## Features (planned)

- Serve the current `devices.json` via HTTP.
- Simple API to query a model.
- Background job to propose new entries with AI (optional).

## Running locally

```bash
cd server
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:8000/devices.json

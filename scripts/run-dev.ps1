# Run dev server for Hermes-Agent on localhost TCP.
# Windows named pipes / UDS are not used in the current FastAPI runtime path.
uvicorn src.hermes.main:app --reload --host 127.0.0.1 --port 8000

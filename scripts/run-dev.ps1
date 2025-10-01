# Run dev server for Hermes-Agent
uvicorn src.hermes.main:app --reload --uds \\\\.\\pipe\\hermes-agent

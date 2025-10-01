# Alternative: Install Hermes-Agent as a service using NSSM (if available)

# Path to python.exe inside venv
\ = (Resolve-Path "C:\Users\nolan\hermes-agent\.venv\Scripts\python.exe").Path

# Application details
\ = "HermesAgent"
\ = "Hermes-Agent MCP Server"

# Configure NSSM service
nssm remove \ confirm
nssm install \ \ -m uvicorn src.hermes.main:app --uds \\\\.\\pipe\\hermes-agent
nssm set \ DisplayName \
nssm set \ Start SERVICE_AUTO_START

Write-Host "? Hermes-Agent service installed with NSSM"

# Install Hermes-Agent as a Windows service using sc.exe

# Path to python.exe inside venv
\ = (Resolve-Path "C:\Users\nolan\hermes-agent\.venv\Scripts\python.exe").Path
\  = "src.hermes.main:app"

# Service name and display name
\ = "HermesAgent"
\ = "Hermes-Agent MCP Server"

# Remove existing service if present
sc.exe delete \ | Out-Null

# Create new service pointing to uvicorn with Hermes-Agent
sc.exe create \ binPath= '\"' + \ + '\" -m uvicorn ' + \ + ' --uds \\\\.\\pipe\\hermes-agent' start= auto DisplayName= \

Write-Host "? Hermes-Agent Windows service installed as '\'"

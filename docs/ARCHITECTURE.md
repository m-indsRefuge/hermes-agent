# Hermes-Agent Architecture (Draft)

## Core Design
- Python + FastAPI MCP server
- Localhost-only transport (TCP on 127.0.0.1 in current runtime)
- Read-only filesystem access (strict allowlist)
- Ephemeral scoped tokens
- Resource limits for 4GB RAM environment

## Service Modes
- Run via uvicorn in dev mode (scripts/run-dev.ps1)
- Run as Windows service (scripts/install-service.ps1 using sc.exe or scripts/install-nssm.ps1 using NSSM)

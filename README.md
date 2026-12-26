# Prelegal

A platform for drafting common legal agreements.

## Quick start

Requires Docker.

```bash
# Mac
scripts/start-mac.sh

# Linux
scripts/start-linux.sh

# Windows (PowerShell)
scripts/start-windows.ps1
```

Open http://localhost:8000. Login accepts any name and email.

To stop:

```bash
scripts/stop-mac.sh      # Mac
scripts/stop-linux.sh    # Linux
scripts/stop-windows.ps1 # Windows
```

The database resets each time the container starts.

## Development

Backend tests:

```bash
cd backend
uv run pytest
```

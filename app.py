"""Unified entry point for Quantum Search Lab (FastAPI + React/TypeScript SPA)."""

from __future__ import annotations

import uvicorn


def main() -> None:
    """Start the Quantum Search Lab web server on http://127.0.0.1:8000."""
    uvicorn.run("api.server:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    main()

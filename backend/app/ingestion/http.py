from __future__ import annotations

import httpx

from app.core.config import settings


def build_http_client(headers: dict[str, str] | None = None) -> httpx.Client:
    default_headers = {
        "Accept": "application/json",
        "User-Agent": settings.ingestion_http_user_agent,
    }
    if headers:
        default_headers.update(headers)
    return httpx.Client(headers=default_headers, timeout=settings.ingestion_http_timeout_seconds)

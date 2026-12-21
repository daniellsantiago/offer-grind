import secrets
import threading
import time
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class StoredPDF:
    content: bytes
    filename: str
    expires_at: float


class CVDownloadStore(Protocol):
    def put(self, content: bytes, filename: str) -> tuple[str, int]: ...

    def get(self, token: str) -> StoredPDF | None: ...


class InMemoryCVDownloadStore:
    """Short-lived in-memory store for generated CV PDFs.

    Works for local execution and single-replica cloud deployments. For multi-replica
    cloud deployments, swap this implementation for shared object storage (e.g., S3/R2).
    """

    def __init__(
        self,
        *,
        ttl_seconds: int = 900,
        max_items: int = 200,
    ) -> None:
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive.")
        if max_items <= 0:
            raise ValueError("max_items must be positive.")
        self._ttl_seconds = ttl_seconds
        self._max_items = max_items
        self._items: dict[str, StoredPDF] = {}
        self._lock = threading.Lock()

    def put(self, content: bytes, filename: str) -> tuple[str, int]:
        now = time.monotonic()
        token = secrets.token_urlsafe(32)
        entry = StoredPDF(
            content=content,
            filename=filename,
            expires_at=now + self._ttl_seconds,
        )
        with self._lock:
            self._evict_expired(now)
            while len(self._items) >= self._max_items:
                oldest_key = next(iter(self._items))
                del self._items[oldest_key]
            self._items[token] = entry
        return token, self._ttl_seconds

    def get(self, token: str) -> StoredPDF | None:
        now = time.monotonic()
        with self._lock:
            self._evict_expired(now)
            return self._items.get(token)

    def _evict_expired(self, now: float) -> None:
        expired = [key for key, item in self._items.items() if item.expires_at <= now]
        for key in expired:
            del self._items[key]

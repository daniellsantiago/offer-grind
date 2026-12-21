import json

from starlette.types import ASGIApp, Receive, Scope, Send

from offer_grind.services.cv_download_store import CVDownloadStore

_DOWNLOAD_PREFIX = "/downloads/"


async def _send_json(send: Send, status: int, payload: dict[str, str]) -> None:
    body = json.dumps(payload).encode("utf-8")
    await send(
        {
            "type": "http.response.start",
            "status": status,
            "headers": [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(body)).encode("ascii")),
                (b"cache-control", b"no-store"),
            ],
        }
    )
    await send({"type": "http.response.body", "body": body})


class CVDownloadMiddleware:
    """ASGI wrapper serving GET /downloads/{token} outside bearer auth.

    Security relies on unguessable 256-bit short-lived tokens (like pre-signed URLs)
    so browsers can open the download link directly without an Authorization header.
    """

    def __init__(self, app: ASGIApp, download_store: CVDownloadStore) -> None:
        self._app = app
        self._download_store = download_store

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return

        path: str = scope.get("path", "")
        if not path.startswith(_DOWNLOAD_PREFIX):
            await self._app(scope, receive, send)
            return

        method: str = scope.get("method", "GET").upper()
        if method not in {"GET", "HEAD"}:
            await _send_json(send, 405, {"error": "method_not_allowed"})
            return

        token = path[len(_DOWNLOAD_PREFIX) :]
        if not token or "/" in token:
            await _send_json(send, 404, {"error": "not_found"})
            return

        stored = self._download_store.get(token)
        if stored is None:
            await _send_json(
                send,
                404,
                {"error": "not_found", "detail": "Download link not found or expired."},
            )
            return

        await send(
            {
                "type": "http.response.start",
                "status": 200,
                "headers": [
                    (b"content-type", b"application/pdf"),
                    (b"content-length", str(len(stored.content)).encode("ascii")),
                    (
                        b"content-disposition",
                        f'attachment; filename="{stored.filename}"'.encode("ascii"),
                    ),
                    (b"cache-control", b"no-store"),
                    (b"x-content-type-options", b"nosniff"),
                ],
            }
        )
        await send(
            {
                "type": "http.response.body",
                "body": b"" if method == "HEAD" else stored.content,
            }
        )

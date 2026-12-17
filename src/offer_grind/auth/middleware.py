import json
from typing import Protocol
from uuid import UUID

import anyio
from starlette.types import ASGIApp, Receive, Scope, Send

from offer_grind.auth.context import reset_current_user_id, set_current_user_id


class TokenAuthenticator(Protocol):
    def authenticate_token(self, raw_token: str) -> UUID | None: ...


def _extract_bearer_token(scope: Scope) -> str | None:
    headers: list[tuple[bytes, bytes]] = scope.get("headers", [])
    for name, value in headers:
        if name.lower() == b"authorization":
            decoded = value.decode("latin-1").strip()
            scheme, _, token = decoded.partition(" ")
            if scheme.lower() == "bearer" and token.strip():
                return token.strip()
            return None
    return None


async def _send_unauthorized(send: Send, detail: str) -> None:
    body = json.dumps({"error": "unauthorized", "detail": detail}).encode("utf-8")
    await send(
        {
            "type": "http.response.start",
            "status": 401,
            "headers": [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(body)).encode("ascii")),
                (b"www-authenticate", b"Bearer"),
            ],
        }
    )
    await send({"type": "http.response.body", "body": body})


class BearerAuthMiddleware:
    """ASGI middleware that authenticates HTTP requests via bearer API tokens."""

    def __init__(self, app: ASGIApp, auth_service: TokenAuthenticator) -> None:
        self._app = app
        self._auth_service = auth_service

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return

        raw_token = _extract_bearer_token(scope)
        if raw_token is None:
            await _send_unauthorized(send, "Missing or malformed Authorization header.")
            return

        user_id = await anyio.to_thread.run_sync(
            self._auth_service.authenticate_token,
            raw_token,
        )
        if user_id is None:
            await _send_unauthorized(send, "Invalid, expired, or revoked token.")
            return

        context_token = set_current_user_id(user_id)
        try:
            await self._app(scope, receive, send)
        finally:
            reset_current_user_id(context_token)

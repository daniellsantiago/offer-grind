from contextvars import ContextVar, Token
from uuid import UUID

_current_user_id: ContextVar[UUID | None] = ContextVar(
    "current_user_id",
    default=None,
)


def set_current_user_id(user_id: UUID) -> Token[UUID | None]:
    """Bind the authenticated user ID to the current async context."""
    return _current_user_id.set(user_id)


def reset_current_user_id(token: Token[UUID | None]) -> None:
    """Restore the previous user ID binding in the current async context."""
    _current_user_id.reset(token)


def get_required_user_id() -> UUID:
    """Return the authenticated user ID or raise if no user is bound."""
    user_id = _current_user_id.get()
    if user_id is None:
        raise RuntimeError("Authenticated user context is missing.")
    return user_id

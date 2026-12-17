from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, sessionmaker

from offer_grind.auth.tokens import generate_api_token, hash_api_token
from offer_grind.models.user import ApiToken, User


class AuthService:
    """Manage users and bearer API tokens."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def create_user(
        self,
        *,
        name: str,
        email: str | None = None,
        token_name: str = "default",
    ) -> tuple[User, str]:
        """Create an active user and initial API token, returning (user, raw_token)."""
        cleaned_name = name.strip()
        if not cleaned_name:
            raise ValueError("User name must not be empty.")

        cleaned_email = email.strip() if email is not None else None
        if cleaned_email == "":
            cleaned_email = None

        raw_token, prefix, token_hash = generate_api_token()
        with self._session_factory() as session:
            user = User(name=cleaned_name, email=cleaned_email)
            session.add(user)
            session.flush()

            api_token = ApiToken(
                user_id=user.id,
                name=token_name.strip() or "default",
                token_prefix=prefix,
                token_hash=token_hash,
            )
            session.add(api_token)
            session.commit()
            session.refresh(user)
            return user, raw_token

    def create_token(self, *, user_id: UUID, name: str = "default") -> str:
        """Issue a new API token for an existing active user."""
        raw_token, prefix, token_hash = generate_api_token()
        with self._session_factory() as session:
            user = session.get(User, user_id)
            if user is None or not user.is_active:
                raise ValueError(f"Active user {user_id} not found.")

            api_token = ApiToken(
                user_id=user.id,
                name=name.strip() or "default",
                token_prefix=prefix,
                token_hash=token_hash,
            )
            session.add(api_token)
            session.commit()
            return raw_token

    def revoke_token(self, *, token_id: UUID) -> None:
        """Revoke an API token by its ID."""
        with self._session_factory() as session:
            api_token = session.get(ApiToken, token_id)
            if api_token is None:
                raise ValueError(f"Token {token_id} not found.")
            if api_token.revoked_at is None:
                api_token.revoked_at = datetime.now(UTC)
                session.commit()

    def authenticate_token(self, raw_token: str) -> UUID | None:
        """Validate a bearer token and return the owning user_id if valid."""
        if not raw_token:
            return None

        token_hash = hash_api_token(raw_token)
        now = datetime.now(UTC)
        with self._session_factory() as session:
            stmt = (
                select(ApiToken)
                .join(User, ApiToken.user_id == User.id)
                .where(
                    ApiToken.token_hash == token_hash,
                    ApiToken.revoked_at.is_(None),
                    or_(ApiToken.expires_at.is_(None), ApiToken.expires_at > now),
                    User.is_active.is_(True),
                )
            )
            api_token = session.scalar(stmt)
            if api_token is None:
                return None

            api_token.last_used_at = func.now()
            session.commit()
            return api_token.user_id

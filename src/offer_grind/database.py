from collections.abc import Generator
from contextlib import contextmanager
from uuid import UUID

from sqlalchemy import Connection, Engine, create_engine, event, text
from sqlalchemy.orm import Session, SessionTransaction, sessionmaker

from offer_grind.config import Settings


def create_database_engine(settings: Settings) -> Engine:
    return create_engine(
        settings.database_url,
        pool_size=settings.database_pool_size,
        max_overflow=settings.database_max_overflow,
        pool_timeout=settings.database_pool_timeout_seconds,
        pool_recycle=settings.database_pool_recycle_seconds,
        pool_pre_ping=True,
    )


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)


@contextmanager
def open_tenant_session(
    session_factory: sessionmaker[Session],
    user_id: UUID,
) -> Generator[Session]:
    """Open a SQLAlchemy session with PostgreSQL RLS bound to user_id."""
    with session_factory() as session:

        @event.listens_for(session, "after_begin")
        def _set_tenant_context(
            _session: Session,
            _transaction: SessionTransaction,
            connection: Connection,
        ) -> None:
            connection.execute(
                text("SELECT set_config('app.current_user_id', :uid, true)"),
                {"uid": str(user_id)},
            )

        yield session

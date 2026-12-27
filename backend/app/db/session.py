"""SQLAlchemy engine, sessionmaker, and FastAPI database session dependency."""

from collections.abc import Generator
from urllib.parse import urlparse

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import Settings, get_settings


def _is_pooled_host(url: str) -> bool:
    """Return True when the database URL targets a PgBouncer-style pooled host."""
    hostname = urlparse(url).hostname or ""
    return "-pooler" in hostname.lower()


def build_engine(settings: Settings | None = None) -> Engine:
    """Build a SQLAlchemy engine tuned for either serverless NullPool or local QueuePool."""
    cfg = settings or get_settings()
    connect_args: dict[str, object] = {
        "connect_timeout": cfg.DB_CONNECT_TIMEOUT_SECONDS,
    }
    # Neon PgBouncer (-pooler) rejects startup `options` such as statement_timeout;
    # statement_timeout is therefore applied only to direct/local connections.
    if not _is_pooled_host(cfg.DATABASE_URL):
        connect_args["options"] = f"-c statement_timeout={cfg.DB_STATEMENT_TIMEOUT_MS}"

    if cfg.effective_db_pool_mode == "nullpool":
        # NullPool creates a fresh connection per checkout; pool_pre_ping would add an
        # unnecessary SELECT 1 round-trip to Neon on every serverless request.
        return create_engine(
            cfg.DATABASE_URL,
            poolclass=NullPool,
            connect_args=connect_args,
        )

    return create_engine(
        cfg.DATABASE_URL,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
        pool_recycle=300,
        connect_args=connect_args,
    )


engine = build_engine()

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """Yield a transactional database session with guaranteed rollback/close."""
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def check_db_readiness() -> bool:
    """Execute a lightweight query to verify PostgreSQL connectivity."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False

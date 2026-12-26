
from sqlalchemy import create_engine
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core.config import settings


if settings.DATABASE_URL.strip():
    # Cloud PostgreSQL database
    DATABASE_URL = make_url(
        settings.DATABASE_URL.strip()
    ).set(drivername="postgresql+psycopg")

else:
    # Local PostgreSQL database
    if not settings.DB_USER or not settings.DB_PASSWORD:
        raise RuntimeError(
            "Local database credentials are missing."
        )

    DATABASE_URL = URL.create(
        drivername="postgresql+psycopg",
        username=settings.DB_USER,
        password=settings.DB_PASSWORD,
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database=settings.DB_NAME,
    )


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()

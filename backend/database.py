import os

from pathlib import Path
from dotenv import load_dotenv

from sqlalchemy import create_engine
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import sessionmaker, DeclarativeBase


load_dotenv(Path(__file__).with_name(".env"))


# Cloud database configuration

cloud_database_url = os.getenv("DATABASE_URL")


if cloud_database_url:

    DATABASE_URL = make_url(
        cloud_database_url
    ).set(
        drivername="postgresql+psycopg2"
    )


# Local database configuration

else:

    DATABASE_URL = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME")
    )


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


class Base(DeclarativeBase):
    pass


def get_db():

    db = SessionLocal()

    try:

        yield db

    finally:

        db.close()
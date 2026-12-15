import os
from sqlalchemy import create_engine
from sqlalchemy.orm import (DeclarativeBase,sessionmaker)


DATABASE_URL = os.environ["DATABASE_URL"]

# Database engine
engine = create_engine(
    DATABASE_URL,
    echo=True,
    pool_pre_ping=True
)

# Database session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False
)

# Base class for ORM models
class Base(DeclarativeBase):
    pass

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

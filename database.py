
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy import create_engine


DATABASE_URL = "postgresql+psycopg://postgres:secret@localhost:5433/job_tracker"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
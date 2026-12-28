from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import settings

if settings.SERVERLESS_EXECUTION:
    url = make_url(settings.DATABASE_URL)
    connect_args: dict[str, int | str] = {"connect_timeout": 5}
    if url.host and url.host.endswith(".pooler.supabase.com"):
        connect_args.update(sslmode="verify-full", sslrootcert=str(Path(__file__).with_name("supabase-ca.crt")))
    engine = create_engine(url, poolclass=NullPool, connect_args=connect_args)
else:
    engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# 2. Create a SessionLocal class
# Each request (e.g., User submits a case) gets its own database session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. Dependency Injection
# This function allows FastAPI to give a database session to any endpoint that asks for it
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
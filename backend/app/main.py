from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1.endpoints import cases, investigations, repository
from app.core.config import settings
from app.db.session import SessionLocal

app = FastAPI(title=settings.PROJECT_NAME)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT"],
    allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "Last-Event-ID"],
)

app.include_router(cases.router, prefix=settings.API_V1_STR, tags=["Cases"])
app.include_router(investigations.router, prefix=settings.API_V1_STR, tags=["Investigations"])
app.include_router(repository.router, prefix=settings.API_V1_STR, tags=["Repositories"])


@app.get("/")
@app.get("/healthz")
def root():
    return {"status": "Court is in session"}


@app.get("/readyz")
def readiness():
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT id FROM investigations LIMIT 0"))
    except SQLAlchemyError:
        raise HTTPException(503, "Investigation storage unavailable.") from None
    return {"status": "ready"}

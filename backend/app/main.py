from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from starlette.middleware.base import RequestResponseEndpoint

from app.accounts.auth import router as account_router
from app.accounts.providers import router as provider_router
from app.api.v1.endpoints import (
    cases,
    investigations,
    live_inference,
    repository,
    research,
)
from app.community.api import router as community_router
from app.community.publication import router as publication_router
from app.core.auth import router as session_router
from app.core.config import settings
from app.db.session import SessionLocal
from app.investigations.tick import router as tick_router

app = FastAPI(title=settings.PROJECT_NAME)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT"],
    allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "Last-Event-ID"],
)

@app.middleware("http")
async def prevent_api_caching(request: Request, call_next: RequestResponseEndpoint) -> Response:
    response = await call_next(request)
    if request.url.path.startswith(settings.API_V1_STR + "/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(SQLAlchemyError)
async def unavailable_storage(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    return JSONResponse(
        {"detail": "Investigation storage temporarily unavailable."},
        status_code=503,
        headers={"Cache-Control": "no-store"},
    )


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError) -> JSONResponse:
    errors = [
        {"loc": item["loc"], "type": item["type"], "msg": item["msg"]}
        for item in exc.errors()
    ]
    return JSONResponse({"detail": errors}, status_code=422, headers={"Cache-Control": "no-store"})


app.include_router(tick_router, prefix=settings.API_V1_STR)
app.include_router(community_router, prefix=settings.API_V1_STR, tags=["Case community"])
app.include_router(publication_router, prefix=settings.API_V1_STR, tags=["Case publication"])
app.include_router(provider_router, prefix=settings.API_V1_STR, tags=["Provider settings"])
app.include_router(account_router, prefix=settings.API_V1_STR, tags=["Accounts"])
app.include_router(session_router, prefix=settings.API_V1_STR, tags=["Owner session"])
app.include_router(cases.router, prefix=settings.API_V1_STR, tags=["Cases"])
app.include_router(live_inference.router, prefix=settings.API_V1_STR, tags=["Live account inference"])
app.include_router(investigations.router, prefix=settings.API_V1_STR, tags=["Investigations"])
app.include_router(repository.router, prefix=settings.API_V1_STR, tags=["Repositories"])
app.include_router(research.router, prefix=settings.API_V1_STR, tags=["Research"])


@app.get("/")
@app.get("/healthz")
def root():
    return {"status": "Court is in session"}


EXPECTED_SCHEMA_HEAD = "8a1fab3dc512"


@app.get("/readyz")
def readiness():
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT id FROM investigations LIMIT 0"))
            schema_heads = tuple(db.scalars(text("SELECT version_num FROM alembic_version ORDER BY version_num")))
            if schema_heads != (EXPECTED_SCHEMA_HEAD,):
                raise HTTPException(503, "Investigation schema unavailable.")
    except SQLAlchemyError:
        raise HTTPException(503, "Investigation storage unavailable.") from None
    return {"status": "ready"}

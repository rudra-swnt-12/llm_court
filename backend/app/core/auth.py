from secrets import compare_digest
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import settings

owner_bearer = HTTPBearer(auto_error=False)


def require_owner(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(owner_bearer)]):
    token = settings.OWNER_TOKEN
    if token is None:
        raise HTTPException(503, "Owner investigations are disabled.")
    if credentials is None or not compare_digest(
        credentials.credentials.encode("utf-8"), token.get_secret_value().encode("utf-8")
    ):
        raise HTTPException(401, "Owner authentication required.", headers={"WWW-Authenticate": "Bearer"})

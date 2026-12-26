from fastapi import APIRouter, Depends, HTTPException, Request
from starlette.concurrency import run_in_threadpool

from app.accounts.auth import require_account
from app.verification.repository import MAX_ARCHIVE_BYTES, ArchiveRejected, inspect_zip

router = APIRouter(dependencies=[Depends(require_account)])


@router.post("/repositories/inspect")
async def inspect_repository(request: Request):
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_ARCHIVE_BYTES:
            raise HTTPException(413, "Upload a ZIP file no larger than 1 MiB.")
        body.extend(chunk)
    try:
        return await run_in_threadpool(inspect_zip, bytes(body))
    except ArchiveRejected as error:
        raise HTTPException(422, str(error)) from None

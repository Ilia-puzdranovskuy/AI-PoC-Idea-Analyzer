import json
from fastapi import APIRouter, UploadFile, Form, File, status, HTTPException

from schemas.constraints import ConstraintsSchema
from dependencies import FileServiceDep, AIServiceDep

router = APIRouter()

__all__ = ["router"]


@router.post("/", status_code=status.HTTP_200_OK)
async def run(
    file_service: FileServiceDep,
    ai_service: AIServiceDep,
    constraints: str = Form(),
    files: list[UploadFile] = File(),
):
    constraints = json.loads(constraints)

    if type(constraints) is not dict:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect data type, expected dict",
        )
    files = await file_service.map_files(files)
    response = await ai_service.run(files, constraints)
    return response

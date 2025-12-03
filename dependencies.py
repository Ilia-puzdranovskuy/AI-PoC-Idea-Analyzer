from fastapi import Depends
from typing import Annotated

from services.file import FileService
from services.ai import AIService

FileServiceDep = Annotated[FileService, Depends(FileService)]
AIServiceDep = Annotated[AIService, Depends(AIService)]

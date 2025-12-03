import io
import os

from fastapi import UploadFile, HTTPException, status
from PyPDF2 import PdfReader
from docx import Document

from schemas.file import FileContentSchema


class FileService:
    def __init__(self):
        self.allowed_formats = ["pdf"]

    async def map_files(self, files: list[UploadFile]) -> list[FileContentSchema]:
        result = []
        for idx, file in enumerate(files):
            file_data = await self.read_file(file)
            file_data.idx = idx
            result.append(file_data)
        return result

    async def read_file(self, file: UploadFile) -> FileContentSchema:
        match self.__get_extension(file):
            case ".pdf":
                return await self._pull_pdf_content(file)
            case ".txt":
                return await self._pull_txt_content(file)
            case ".docx":
                return await self._pull_docx_content(file)
            case _:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Unsupported format for file {file.filename}",
                )

    async def _pull_pdf_content(self, file: UploadFile) -> FileContentSchema:
        content = await file.read()
        reader = PdfReader(io.BytesIO(content))

        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""

        return FileContentSchema(content=text, name=file.filename)

    async def _pull_txt_content(self, file: UploadFile) -> FileContentSchema:
        content = await file.read()
        text = content.decode("utf-8")
        return FileContentSchema(content=text, name=file.filename)

    async def _pull_docx_content(self, file: UploadFile) -> FileContentSchema:
        content = await file.read()
        document = Document(io.BytesIO(content))
        paragraphs = [p.text for p in document.paragraphs]
        text = "\n".join(paragraphs)
        return FileContentSchema(filename=file.filename, content=text)

    def __get_extension(self, file: UploadFile) -> str:
        _, ext = os.path.splitext(file.filename)
        return ext

from pydantic import BaseModel, Field


class FileContentSchema(BaseModel):
    content: str = Field(..., description="File content")
    name: str = Field(..., description="File name")
    idx: int = Field(0)

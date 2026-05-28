from pydantic import BaseModel, Field


class Post(BaseModel):
    userId: int = Field(gt=0)
    id: int = Field(gt=0)
    title: str
    body: str
from pydantic import BaseModel, ConfigDict, Field

from .models import Column


class CardCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    column: Column = Column.todo


class CardUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None


class CardMove(BaseModel):
    column: Column
    position: int = Field(ge=0)


class CardOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    column: Column
    position: int

from pydantic import BaseModel, ConfigDict, Field


class TaskCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=200)
    completed: bool = False


class TaskRead(TaskCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int

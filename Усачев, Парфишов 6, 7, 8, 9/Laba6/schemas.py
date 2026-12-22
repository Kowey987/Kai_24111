from pydantic import BaseModel, ConfigDict, Field
from database import TaskStatus

class TaskCreate(BaseModel):
    task_name: str = Field(..., min_length = 1, max_length=200, description="Название задачи")
    status: TaskStatus = Field(default=TaskStatus.NEW, description="Статус задачи")

class TaskUpdate(BaseModel):
    task_name: str | None = Field(default=None, min_length=1, max_length=200)
    status: TaskStatus | None = None

class TaskRead(BaseModel):
    id: int
    task_name: str
    status: TaskStatus

    model_config = ConfigDict(from_attributes=True)
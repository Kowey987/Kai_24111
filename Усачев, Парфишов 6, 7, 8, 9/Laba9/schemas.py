from pydantic import BaseModel, ConfigDict, Field
from database import TaskStatus

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=100)

class UserRead(BaseModel):
    id: int
    username: str

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None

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
    owner_id: int

    model_config = ConfigDict(from_attributes=True)
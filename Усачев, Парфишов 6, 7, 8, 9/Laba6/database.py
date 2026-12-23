from enum import Enum
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy import create_engine, Column, Integer, String, Enum as SAEnum

SQLALCHEMY_DATABASE_URL = "postgresql://postgres:123@127.0.0.1:5432/db_for_python"
engine = create_engine(SQLALCHEMY_DATABASE_URL)

class TaskStatus(str, Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    DONE = "done"

class Base(DeclarativeBase): pass
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    task_name = Column(String, nullable=False)
    status = Column(
        SAEnum(TaskStatus, name="task_status"),
        nullable=False,
        default=TaskStatus.NEW
    )

SessionLocal = sessionmaker(autoflush=False, bind=engine)

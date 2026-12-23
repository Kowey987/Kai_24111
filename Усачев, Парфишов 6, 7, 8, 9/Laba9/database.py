from enum import Enum
from sqlalchemy.orm import DeclarativeBase, sessionmaker, relationship
from sqlalchemy import (
    create_engine, Column,
    Integer, String,
    Enum as SAEnum, ForeignKey)

SQLALCHEMY_DATABASE_URL = "postgresql://postgres:123@127.0.0.1:5432/db_for_python"
engine = create_engine(SQLALCHEMY_DATABASE_URL)

class TaskStatus(str, Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    DONE = "done"

class Base(DeclarativeBase): pass

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

    tasks = relationship("Task", back_populates="owner")

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    task_name = Column(String, nullable=False)
    status = Column(
        SAEnum(TaskStatus, name="task_status"),
        nullable=False,
        default=TaskStatus.NEW
    )

    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    owner = relationship("User", back_populates="tasks")

SessionLocal = sessionmaker(autoflush=False, bind=engine)

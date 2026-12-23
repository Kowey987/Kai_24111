from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from auth import create_token, get_current_user, password_hash
from database import Base, engine, Task, User, get_db
from schemas import TaskCreate, TaskRead, Token, UserCreate, UserRead

Base.metadata.create_all(bind=engine)
app = FastAPI(title="To-Do List with Auth")


@app.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db: Session = Depends(get_db)):
    user = User(username=data.username, password_hash=password_hash.hash(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Пользователь уже существует")
    db.refresh(user)
    return user


@app.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == form.username))
    if user is None or not password_hash.verify(form.password, user.password_hash):
        raise HTTPException(
            status_code=401, detail="Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=create_token(user.id))


def find_task(task_id: int, owner_id: int, db: Session):
    task = db.scalar(select(Task).where(Task.id == task_id, Task.owner_id == owner_id))
    if task is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return task


@app.get("/tasks", response_model=list[TaskRead])
def get_tasks(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Task).where(Task.owner_id == user.id).order_by(Task.id)).all()


@app.get("/tasks/{task_id}", response_model=TaskRead)
def get_task(task_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return find_task(task_id, user.id, db)


@app.post("/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(data: TaskCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    task = Task(title=data.title, completed=data.completed, owner_id=user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.put("/tasks/{task_id}", response_model=TaskRead)
def update_task(task_id: int, data: TaskCreate,
                user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    task = find_task(task_id, user.id, db)
    task.title = data.title
    task.completed = data.completed
    db.commit()
    db.refresh(task)
    return task


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    task = find_task(task_id, user.id, db)
    db.delete(task)
    db.commit()
    return {"detail": "Задача удалена"}

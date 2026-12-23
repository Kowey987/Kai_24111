# To-Do List API
REST API для создания, просмотра, изменения и удаления задач. Задачи хранятся в SQLite, база tasks.db создается при запуске.

Стек  
`FastAPI`, `SQLAlchemy`, `Pydantic`.

## Запуск программы

Из папки лабораторной:

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```
или
```bash
python -m uvicorn main:app --reload
```

Открыть http://localhost:8000/docs.

- `POST /tasks` — создать задачу (title, completed).
- `GET /tasks` — список задач.
- `GET /tasks/{task_id}` — получить задачу по ID.
- `PUT /tasks/{task_id}` — обновить название и статус.
- `DELETE /tasks/{task_id}` — удалить задачу.

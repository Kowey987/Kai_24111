# Password generator
Генератор случайных паролей с выбором длины и типов символов. В пароле присутствует хотя бы один символ каждого выбранного типа.

Стек  
`secrets`, `string`, `FastAPI`.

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

Открыть http://localhost:8000/docs и выполнить `POST /generate`.

Консольная версия:

```bash
python main.py
```

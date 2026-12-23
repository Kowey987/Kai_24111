# File organizer
Сортировка файлов по расширениям. Создает папки Images, Documents, Archives и другие, перемещает в них файлы и выводит лог перемещений. При совпадении имен добавляет номер к имени файла.

Стек  
`Pathlib`, `shutil`, `FastAPI`.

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

Открыть http://localhost:8000/docs и выполнить `POST /organize`, указав путь к папке. Для проверки можно создать отдельную папку с несколькими файлами.

Запуск в консоли:

```bash
python main.py "C:/Users/iskan/Downloads/test"
```

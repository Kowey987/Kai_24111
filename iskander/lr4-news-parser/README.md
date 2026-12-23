# News parser
Парсер заголовков из общего архива новостей Альметьевска на сайте tatarstan.ru. Можно собрать новости с нескольких страниц и сохранить их в CSV и JSON.

Стек  
`requests`, `BeautifulSoup4`, `httpx`, `FastAPI`.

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

- `GET /news` — получить заголовки (параметр pages от 1 до 5).
- `POST /news/save` — сохранить результаты в news.csv и news.json.

Запуск обычного и асинхронного скриптов:

```bash
python main.py
python async_parser.py
```

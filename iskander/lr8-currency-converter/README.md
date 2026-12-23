# Currency converter
Конвертер валют с графическим интерфейсом Tkinter. Использует курсы [Банка России](https://www.cbr.ru/development/sxml/) и рассчитывает обмен через рубль.

Стек  
`Tkinter`, `requests`, `FastAPI`.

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

Открыть http://localhost:8000/docs и вызвать `GET /convert`, передав сумму и валюты source и target.

Для запуска приложения с окном:

```bash
python main.py
```

Ввести сумму, выбрать исходную и целевую валюты, нажать "Конвертировать".

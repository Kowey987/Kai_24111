# Weather bot
Telegram-бот для получения текущей погоды по названию города. Показывает температуру, ощущаемую температуру, скорость ветра и описание погоды.

Стек  
`Aiogram`, `FastAPI`, `httpx`, [Open-Meteo](https://open-meteo.com/).

## Запуск программы

Для Telegram создать бота через @BotFather, скопировать `.env.ex` в `.env` и вписать токен в поле `BOT_TOKEN`. Для проверки через HTTP токен не нужен.

Из папки лабораторной:

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```
или
```bash
python -m uvicorn main:app --reload
```

Открыть http://localhost:8000/docs и вызвать `GET /weather`, например с городом Казань. Если указан токен, бот также отвечает в Telegram после команды /start.

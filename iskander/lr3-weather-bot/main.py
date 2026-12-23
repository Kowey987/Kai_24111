import asyncio
import os
from contextlib import asynccontextmanager, suppress

import httpx
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query

load_dotenv()
dp = Dispatcher()

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
WEATHER_CODES = {
    0: "Ясно", 1: "Преимущественно ясно", 2: "Переменная облачность", 3: "Пасмурно",
    45: "Туман", 48: "Туман",
    51: "Морось", 53: "Морось", 55: "Морось", 56: "Ледяная морось", 57: "Ледяная морось",
    61: "Дождь", 63: "Дождь", 65: "Сильный дождь",
    66: "Ледяной дождь", 67: "Ледяной дождь",
    71: "Снег", 73: "Снег", 75: "Сильный снег", 77: "Снежные зерна",
    80: "Ливень", 81: "Ливень", 82: "Сильный ливень",
    85: "Снегопад", 86: "Снегопад", 95: "Гроза", 96: "Гроза с градом", 99: "Гроза с градом",
}


async def get_weather(city: str):
    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(GEOCODING_URL, params={
            "name": city.strip(), "count": 1, "language": "ru",
        })
        response.raise_for_status()
        places = response.json().get("results", [])
        if not places:
            raise ValueError("Город не найден")

        place = places[0]
        response = await client.get(WEATHER_URL, params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,apparent_temperature,wind_speed_10m,weather_code",
            "wind_speed_unit": "ms",
        })
        response.raise_for_status()
        weather = response.json()["current"]

    return {
        "city": place["name"],
        "temperature": weather["temperature_2m"],
        "feels_like": weather["apparent_temperature"],
        "wind_speed": weather["wind_speed_10m"],
        "description": WEATHER_CODES.get(weather["weather_code"], "Неизвестно"),
    }


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer("Привет! Напиши название города, чтобы узнать погоду.")


@dp.message(F.text)
async def city_handler(message: Message):
    try:
        weather = await get_weather(message.text)
    except ValueError:
        await message.answer("Город не найден. Проверь название.")
        return
    except (httpx.HTTPError, KeyError):
        await message.answer("Не удалось получить погоду. Попробуй позже.")
        return

    await message.answer(
        f'{weather["city"]}: {weather["description"]}\n'
        f'Температура: {weather["temperature"]} °C\n'
        f'Ощущается как: {weather["feels_like"]} °C\n'
        f'Ветер: {weather["wind_speed"]} м/с'
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    token = os.getenv("BOT_TOKEN")
    if not token:
        yield
        return

    bot = Bot(token=token)
    task = asyncio.create_task(dp.start_polling(
        bot, handle_signals=False, close_bot_session=False,
    ))
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
        await bot.session.close()


app = FastAPI(title="Weather Bot", lifespan=lifespan)


@app.get("/weather")
async def weather(city: str = Query(min_length=2)):
    try:
        return await get_weather(city)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except (httpx.HTTPError, KeyError):
        raise HTTPException(status_code=502, detail="Сервис погоды недоступен")

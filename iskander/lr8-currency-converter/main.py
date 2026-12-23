import math
import queue
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Literal
from xml.etree import ElementTree

import requests
from fastapi import FastAPI, HTTPException, Query

app = FastAPI(title="Currency Converter")

CBR_URL = "https://www.cbr.ru/scripts/XML_daily.asp"
CURRENCIES = ("RUB", "USD", "EUR", "CNY", "GBP", "JPY", "KZT", "BYN")
Currency = Literal["RUB", "USD", "EUR", "CNY", "GBP", "JPY", "KZT", "BYN"]


def convert(amount: float, source: str, target: str):
    if not math.isfinite(amount) or amount < 0:
        raise ValueError("Введите неотрицательное число")

    date = None
    rate = 1.0
    if source != target:
        response = requests.get(CBR_URL, timeout=15)
        response.raise_for_status()
        root = ElementTree.fromstring(response.content)
        date = root.attrib.get("Date")
        rates = {"RUB": 1.0}
        for item in root.findall("Valute"):
            code = item.findtext("CharCode")
            value = float(item.findtext("Value").replace(",", "."))
            nominal = int(item.findtext("Nominal"))
            rates[code] = value / nominal
        rate = rates[source] / rates[target]

    return {
        "amount": amount,
        "from": source,
        "to": target,
        "rate": round(rate, 6),
        "result": round(amount * rate, 2),
        "date": date,
    }


@app.get("/convert")
def convert_currency(amount: float = Query(default=100, ge=0, le=1e12),
                     source: Currency = "USD", target: Currency = "RUB"):
    try:
        return convert(amount, source, target)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except (requests.RequestException, ElementTree.ParseError, KeyError):
        raise HTTPException(status_code=502, detail="Не удалось загрузить курс валют")


def main():
    root = tk.Tk()
    root.title("Конвертер валют")
    root.geometry("390x250")

    frame = ttk.Frame(root, padding=20)
    frame.pack(fill="both", expand=True)
    amount = tk.StringVar(value="100")
    source = tk.StringVar(value="USD")
    target = tk.StringVar(value="RUB")
    result = tk.StringVar(value="")
    replies = queue.Queue()

    ttk.Label(frame, text="Сумма").grid(row=0, column=0, sticky="w")
    ttk.Entry(frame, textvariable=amount).grid(row=0, column=1, pady=5)
    ttk.Label(frame, text="Из валюты").grid(row=1, column=0, sticky="w")
    ttk.Combobox(frame, textvariable=source, values=CURRENCIES,
                 state="readonly").grid(row=1, column=1, pady=5)
    ttk.Label(frame, text="В валюту").grid(row=2, column=0, sticky="w")
    ttk.Combobox(frame, textvariable=target, values=CURRENCIES,
                 state="readonly").grid(row=2, column=1, pady=5)

    def worker(value, from_currency, to_currency):
        try:
            data = convert(value, from_currency, to_currency)
            replies.put(f'{data["result"]:.2f} {to_currency}\nКурс: {data["rate"]}')
        except (requests.RequestException, ElementTree.ParseError, KeyError, ValueError):
            replies.put("Не удалось выполнить конвертацию")

    def show_result():
        try:
            result.set(replies.get_nowait())
            button.config(state="normal")
        except queue.Empty:
            root.after(100, show_result)

    def on_convert():
        try:
            value = float(amount.get().replace(",", "."))
            if not math.isfinite(value) or value < 0 or value > 1e12:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную сумму")
            return

        button.config(state="disabled")
        result.set("Загрузка курса...")
        threading.Thread(target=worker, args=(value, source.get(), target.get()),
                         daemon=True).start()
        root.after(100, show_result)

    button = ttk.Button(frame, text="Конвертировать", command=on_convert)
    button.grid(row=3, column=0, columnspan=2, pady=10)
    ttk.Label(frame, textvariable=result).grid(row=4, column=0, columnspan=2)
    root.mainloop()


if __name__ == "__main__":
    main()

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import requests

FF_URL = "https://api.frankfurter.app/latest"
CBR_URL = "https://www.cbr-xml-daily.ru/daily_json.js"
CURRENCIES = ["USD", "EUR", "GBP", "JPY", "CNY", "RUB", "CAD", "AUD"]

def fetch_rate(from_cur, to_cur):
    if from_cur == to_cur:
        return 1.0
    try:
        if "RUB" in (from_cur, to_cur):
            response = requests.get(CBR_URL, timeout=10)
            response.raise_for_status()
            data = response.json()["Valute"]

            def to_rub(cur):
                if cur == "RUB":
                    return 1.0
                return data[cur]["Value"] / data[cur]["Nominal"]

            return to_rub(from_cur) / to_rub(to_cur)
        else:
            response = requests.get(FF_URL,
                                    params={"from": from_cur, "to": to_cur},
                                    timeout=10)
            response.raise_for_status()
            return float(response.json()["rates"][to_cur])
    except Exception as e:
        print("Ошибка: ", e)
        return None

class ConverterApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Конвертер валют")
        self.root.geometry("420x280")
        # self.root.resizable(False, False)

        container = ttk.Frame(root)
        container.pack(expand=True)

        ttk.Label(container,
                text="Конвертер валют",
                font=("Arial", 16, "bold")).grid(row=0, column=0, columnspan=3, pady=10)
        
        ttk.Label(container, text="Сумма: ").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.amount_var = tk.StringVar(value="1")
        ttk.Entry(container, textvariable=self.amount_var, width=15).grid(
            row=1, column=1, padx=10, pady=5, sticky="w"
        )

        ttk.Label(container, text="Из:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.from_var = tk.StringVar(value="USD")
        ttk.Combobox(container, textvariable=self.from_var, values=CURRENCIES,
                     state="readonly", width=12).grid(
            row=2, column=1, padx=10, pady=5, sticky="w"
        )

        ttk.Label(container, text="В:").grid(row=3, column=0, padx=10, pady=5, sticky="w")
        self.to_var = tk.StringVar(value="EUR")
        ttk.Combobox(container, textvariable=self.to_var, values=CURRENCIES,
                     state="readonly", width=12).grid(
            row=3, column=1, padx=10, pady=5, sticky="w"
        )

        self.convert_btn = ttk.Button(container, text="Конвертировать", command=self.on_convert)
        self.convert_btn.grid(row=4, column=0, columnspan=2, pady=10)

        self.result_var = tk.StringVar(value="")
        ttk.Label(container, textvariable=self.result_var,
                  font=("Arial", 13, "bold"), foreground="green").grid(
            row=5, column=0, columnspan=2, pady=5
        )

        self.status_var = tk.StringVar(value="Готово")
        ttk.Label(container, textvariable=self.status_var, foreground="gray").grid(
            row=6, column=0, columnspan=2, pady=5
        )

    def on_convert(self):
        try:
            amount = float(self.amount_var.get().replace(",", "."))
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное число")
            return

        from_cur = self.from_var.get()
        to_cur = self.to_var.get()

        self.convert_btn.config(state="disabled")
        self.status_var.set("Загрузка курса...")
        self.result_var.set("")

        threading.Thread(
            target=self._worker,
            args=(amount, from_cur, to_cur),
            daemon=True,
        ).start()

    def _worker(self, amount, from_cur, to_cur):
        rate = fetch_rate(from_cur, to_cur)
        self.root.after(0, self._show_result, rate, amount, from_cur, to_cur)

    def _show_result(self, rate, amount, from_cur, to_cur):
        self.convert_btn.config(state="normal")

        if rate is None:
            self.status_var.set("Ошибка загрузки")
            messagebox.showerror("Ошибка", "Не удалось получить курс. Проверьте интернет.")
            return

        result = amount * rate
        self.result_var.set(f"{amount:.2f} {from_cur} = {result:.2f} {to_cur}")
        self.status_var.set(f"Курс: 1 {from_cur} = {rate:.4f} {to_cur}")

def main():
    root = tk.Tk()
    ConverterApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()

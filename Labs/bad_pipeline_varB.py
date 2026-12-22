import random
import time
import tracemalloc

LOG_FILE = "server_logs.txt"


def generate_logs(filename: str, lines_count: int = 300_000):
    random.seed(42)
    services = ["auth", "billing", "search", "gateway", "profile"]
    with open(filename, "w", encoding="utf-8") as f:
        for i in range(lines_count):
            srv = random.choice(services)
            latency = round(random.uniform(10.0, 500.0), 2)
            if i % 1500 == 0:
                latency = round(random.uniform(2000.0, 5000.0), 2)  # Аномалия
            f.write(f"2026-10-12T10:00:{i%60:02d} | {srv} | {latency}\n")


# ПРОБЛЕМА 1: Загрузка всего файла в память и создание промежуточных списков
def read_and_parse(filename: str) -> list[dict]:
    with open(filename, "r", encoding="utf-8") as f:
        raw_lines = f.readlines()

    parsed = []
    for line in raw_lines:
        parts = line.strip().split(" | ")
        parsed.append({"ts": parts[0], "service": parts[1], "latency": float(parts[2])})
    return parsed


# ПРОБЛЕМА 2 (Вариант Б): Утечка памяти через замыкание (closure)
def create_anomaly_detector(threshold: float = 1500.0):
    audit_trail = []  # Захваченная переменная в __closure__, растет бесконечно

    def detector(record: dict) -> bool:
        audit_trail.append(record)  # Удерживает ссылки на все словари в памяти
        return record["latency"] > threshold

    return detector


detect_anomaly = create_anomaly_detector(1500.0)


# ПРОБЛЕМА 3: Неэффективный расчет скользящего окна O(N * W) через срезы
def process_stream(records: list[dict]):
    anomalies_count = 0
    service_windows = {}
    last_averages = {}

    for rec in records:
        if detect_anomaly(rec):
            anomalies_count += 1

        srv = rec["service"]
        if srv not in service_windows:
            service_windows[srv] = []

        service_windows[srv].append(rec["latency"])
        # Каждый раз берем срез и заново суммируем 100 элементов
        window = service_windows[srv][-100:]
        last_averages[srv] = sum(window) / len(window)

    return anomalies_count, last_averages


if __name__ == "__main__":
    print("Генерация тестовых данных (Вариант Б)...")
    generate_logs(LOG_FILE, 300_000)

    tracemalloc.start()
    start_time = time.perf_counter()

    data = read_and_parse(LOG_FILE)
    anomalies, averages = process_stream(data)

    elapsed = time.perf_counter() - start_time
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print(f"Найдено аномалий: {anomalies}")
    print(f"Финальные средние: { {k: round(v, 4) for k, v in averages.items()} }")
    print(f"Время выполнения: {elapsed:.3f} сек")
    print(f"Пиковая память: {peak / 1024 / 1024:.2f} МБ")

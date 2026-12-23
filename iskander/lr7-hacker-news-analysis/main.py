import io
import json
import re
import zipfile
from collections import Counter
from functools import lru_cache
from pathlib import Path
from threading import Lock

import pandas as pd
import requests
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from matplotlib.figure import Figure

app = FastAPI(title="Hacker News Analysis")

DATASET_URL = "https://www.kaggle.com/api/v1/datasets/download/hacker-news/hacker-news-posts"
CSV_PATH = Path(__file__).with_name("HN_posts_year_to_Sep_26_2016.csv")
ZIP_PATH = CSV_PATH.with_suffix(".zip")
DOWNLOAD_LOCK = Lock()

STOP_WORDS = set("""
    the a an and of to in for is on with by at from it as be are was were
    how what why when where who which that this you your our about or
    has have can will do does not new show ask hn
""".split())


@lru_cache(maxsize=1)
def load_data():
    with DOWNLOAD_LOCK:
        if CSV_PATH.exists():
            path = CSV_PATH
        else:
            path = ZIP_PATH
            if not path.exists():
                response = requests.get(DATASET_URL, timeout=120)
                response.raise_for_status()
                with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
                    if CSV_PATH.name not in archive.namelist():
                        raise ValueError("CSV-файл не найден в архиве")
                path.write_bytes(response.content)

    data = pd.read_csv(path, usecols=["title", "num_points", "num_comments", "created_at"])
    data["num_points"] = pd.to_numeric(data["num_points"], errors="coerce")
    data["num_comments"] = pd.to_numeric(data["num_comments"], errors="coerce")
    data["created_at"] = pd.to_datetime(data["created_at"], format="%m/%d/%Y %H:%M", errors="coerce")
    data = data.dropna()
    if data.empty:
        raise ValueError("В датасете нет подходящих записей")
    data["hour"] = data["created_at"].dt.hour
    return data


def analyze(data):
    threshold = data["num_points"].quantile(0.9)
    top_posts = data[data["num_points"] >= threshold]
    words = Counter()
    for title in top_posts["title"]:
        tokens = re.findall(r"[a-z]+", title.lower())
        words.update(word for word in tokens if len(word) > 2 and word not in STOP_WORDS)

    by_hour = data.groupby("hour")["num_points"].agg(["mean", "count"])
    best_hour = int(by_hour["mean"].idxmax())
    correlation = data["num_comments"].corr(data["num_points"])
    return {
        "posts": len(data),
        "top_posts": len(top_posts),
        "top_points_threshold": float(threshold),
        "popular_words": [{"word": word, "count": count} for word, count in words.most_common(15)],
        "best_hour": best_hour,
        "average_points": round(float(by_hour.loc[best_hour, "mean"]), 2),
        "comments_points_correlation": None if pd.isna(correlation) else round(float(correlation), 3),
    }


def draw_charts(data):
    summary = analyze(data)
    figure = Figure(figsize=(12, 8), layout="constrained")
    axes = figure.subplots(2, 2)

    words = summary["popular_words"][:10]
    axes[0, 0].barh([item["word"] for item in reversed(words)],
                   [item["count"] for item in reversed(words)])
    axes[0, 0].set_title("Слова в популярных заголовках")

    hourly = data.groupby("hour")["num_points"].mean()
    axes[0, 1].bar(hourly.index, hourly.values, color="seagreen")
    axes[0, 1].set_title("Среднее число очков по часам")
    axes[0, 1].set_xlabel("Час публикации (время датасета)")
    axes[0, 1].set_ylabel("Очки")

    sample = data.sample(n=min(5000, len(data)), random_state=42)
    axes[1, 0].scatter(sample["num_comments"], sample["num_points"], alpha=0.25, s=8)
    axes[1, 0].set_title("Комментарии и рейтинг (выборка)")
    axes[1, 0].set_xlabel("Комментарии")
    axes[1, 0].set_ylabel("Очки")

    data.groupby("hour").size().plot.bar(ax=axes[1, 1], color="steelblue")
    axes[1, 1].set_title("Число публикаций по часам")
    axes[1, 1].set_xlabel("Час")
    axes[1, 1].tick_params(axis="x", labelsize=8)
    output = io.BytesIO()
    figure.savefig(output, format="png")
    return output.getvalue()


@app.get("/analysis")
def get_analysis():
    try:
        return analyze(load_data())
    except (requests.RequestException, OSError, ValueError, zipfile.BadZipFile):
        raise HTTPException(status_code=502, detail="Не удалось загрузить или прочитать датасет")


@app.get("/charts")
def get_charts():
    try:
        return Response(draw_charts(load_data()), media_type="image/png")
    except (requests.RequestException, OSError, ValueError, zipfile.BadZipFile):
        raise HTTPException(status_code=502, detail="Не удалось построить графики")


if __name__ == "__main__":
    data = load_data()
    print(json.dumps(analyze(data), ensure_ascii=False, indent=2))
    Path("charts.png").write_bytes(draw_charts(data))
    print("Графики сохранены в charts.png")

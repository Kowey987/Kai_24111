import argparse
import shutil
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="File Organizer")

EXTENSIONS = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp"},
    "Documents": {".txt", ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".csv", ".pptx"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Videos": {".mp4", ".avi", ".mkv", ".mov"},
    "Audio": {".mp3", ".wav", ".ogg", ".flac"},
    "Programs": {".exe", ".msi"},
}


class Folder(BaseModel):
    path: str


def organize_files(path: str):
    folder = Path(path).expanduser().resolve()
    if not folder.is_dir():
        raise ValueError("Папка не найдена")

    moved = []
    for file in folder.iterdir():
        if not file.is_file() or file.is_symlink():
            continue

        category = "Other"
        for name, extensions in EXTENSIONS.items():
            if file.suffix.lower() in extensions:
                category = name
                break

        destination = folder / category
        destination.mkdir(exist_ok=True)
        target = destination / file.name
        number = 1
        while target.exists():
            target = destination / f"{file.stem}_{number}{file.suffix}"
            number += 1

        shutil.move(file, target)
        moved.append({"file": file.name, "destination": str(target)})
        print(f"{file.name} -> {target}")

    return moved


@app.post("/organize")
def organize(data: Folder):
    try:
        moved = organize_files(data.path)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except OSError as error:
        raise HTTPException(status_code=400, detail=str(error))
    return {"count": len(moved), "files": moved}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Сортировщик файлов")
    parser.add_argument("path", help="Путь к папке с файлами")
    args = parser.parse_args()
    try:
        print(f"Перемещено файлов: {len(organize_files(args.path))}")
    except (ValueError, OSError) as error:
        print(error)

# Image classifier
API для классификации изображений с помощью предобученной нейросети MobileNetV2. Возвращает три наиболее вероятных класса ImageNet с их вероятностями.

Стек  
`FastAPI`, `TensorFlow`, `Keras`, `Pillow`, `NumPy`.

## Запуск программы

Рекомендуется Python 3.12. Из папки лабораторной:

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```
или
```bash
python -m uvicorn main:app --reload
```

Открыть http://localhost:8000/docs, выполнить `POST /predict` и загрузить картинку (например, кошки или собаки).

При первом запросе автоматически скачиваются веса модели и список классов, поэтому нужен интернет.

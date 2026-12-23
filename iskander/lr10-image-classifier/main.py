from functools import lru_cache

import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError
from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2, decode_predictions, preprocess_input

app = FastAPI(title="Image Classifier")


@lru_cache(maxsize=1)
def get_model():
    return MobileNetV2(weights="imagenet")


@app.post("/predict")
def predict(file: UploadFile = File(...)):
    try:
        with Image.open(file.file) as image:
            image = image.convert("RGB").resize((224, 224))
            array = np.asarray(image, dtype=np.float32)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise HTTPException(status_code=400, detail="Загрузите изображение")

    batch = preprocess_input(np.expand_dims(array, axis=0))
    model = get_model()
    prediction = model(batch, training=False).numpy()
    classes = decode_predictions(prediction, top=3)[0]
    return {
        "predictions": [
            {"label": label, "probability": round(float(probability), 4)}
            for _, label, probability in classes
        ]
    }
